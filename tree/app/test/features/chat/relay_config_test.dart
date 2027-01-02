import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/http_relay_transport.dart';
import 'package:majlis_app/features/chat/relay_config_screen.dart';
import 'package:majlis_app/features/chat/secure_relay_config_store.dart';
import 'package:majlis_app/features/security/secure_key_store.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';
import 'package:majlis_app/main.dart';

class _FakeKeyStore implements KeyStore {
  final Map<String, String> values = {};
  bool dropWrites = false;
  bool dropDeletes = false;

  @override
  Future<void> write(String key, String value) async {
    if (!dropWrites) values[key] = value;
  }

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> delete(String key) async {
    if (!dropDeletes) values.remove(key);
  }

  @override
  Future<bool> contains(String key) async => values.containsKey(key);
}

RelayConfig _config() => RelayConfig.validated(
  endpoint: 'https://relay.example.com/prefix/',
  enqueueToken: 'enq-token',
  pollToken: 'poll-token',
  ackToken: 'ack-token',
);

void main() {
  group('RelayConfig.validated', () {
    test('normalizes endpoint exactly like the transport', () {
      expect(_config().endpoint.toString(), 'https://relay.example.com/prefix');
      expect(_config().tokens.enqueue, 'enq-token');
    });

    test('rejects cleartext non-loopback, userinfo, query, fragment', () {
      for (final endpoint in [
        'http://relay.example.com',
        'https://user:pass@relay.example.com',
        'https://relay.example.com?x=1',
        'https://relay.example.com#frag',
        'not a url',
        '',
      ]) {
        expect(
          () => RelayConfig.validated(
            endpoint: endpoint,
            enqueueToken: 'a',
            pollToken: 'b',
            ackToken: 'c',
          ),
          throwsFormatException,
          reason: endpoint,
        );
      }
    });

    test('repeated trailing slashes normalize idempotently and '
        'round-trip through save/load (review must-fix)', () async {
      for (final endpoint in [
        'https://relay.example.com/prefix//',
        'https://relay.example.com//',
        'https://relay.example.com///',
      ]) {
        final config = RelayConfig.validated(
          endpoint: endpoint,
          enqueueToken: 'a',
          pollToken: 'b',
          ackToken: 'c',
        );
        expect(config.endpoint.path.endsWith('/'), isFalse, reason: endpoint);
        final store = SecureRelayConfigStore(_FakeKeyStore());
        await store.save(config);
        final loaded = await store.load();
        expect(loaded!.endpoint, config.endpoint, reason: endpoint);
      }
    });

    test('accepts http loopback for development', () {
      final config = RelayConfig.validated(
        endpoint: 'http://127.0.0.1:8787',
        enqueueToken: 'a',
        pollToken: 'b',
        ackToken: 'c',
      );
      expect(config.endpoint.host, '127.0.0.1');
    });

    test('rejects missing/whitespace tokens without echoing them', () {
      for (final token in ['', '  ', 'has space', 'tab\ttoken', 'ünïcode']) {
        try {
          RelayConfig.validated(
            endpoint: 'https://relay.example.com',
            enqueueToken: token,
            pollToken: 'b',
            ackToken: 'c',
          );
          fail('expected FormatException for token: $token');
        } on FormatException catch (e) {
          if (token.trim().isNotEmpty) {
            expect(e.message, isNot(contains(token.trim())));
          }
        }
      }
    });
  });

  group('SecureRelayConfigStore', () {
    late _FakeKeyStore keyStore;
    late SecureRelayConfigStore store;

    setUp(() {
      keyStore = _FakeKeyStore();
      store = SecureRelayConfigStore(keyStore);
    });

    test(
      'absent config loads null; save/load round-trips; clear removes',
      () async {
        expect(await store.load(), isNull);
        await store.save(_config());
        final loaded = await store.load();
        expect(loaded!.endpoint, _config().endpoint);
        expect(loaded.tokens.poll, 'poll-token');
        await store.clear();
        expect(await store.load(), isNull);
        expect(keyStore.values, isEmpty);
      },
    );

    test(
      'corrupt records throw on load and are never treated as absent',
      () async {
        await store.save(_config());
        final good = jsonDecode(
          keyStore.values[SecureRelayConfigStore.storageKey]!,
        ) as Map<String, dynamic>;
        final variants = <String, String>{
          'not json': 'nope',
          'wrong version': jsonEncode({...good, 'v': 2}),
          'extra field': jsonEncode({...good, 'extra': 1}),
          'missing token': jsonEncode({...good}..remove('ack')),
          'cleartext endpoint': jsonEncode({
            ...good,
            'endpoint': 'http://relay.example.com',
          }),
          'non-canonical endpoint': jsonEncode({
            ...good,
            'endpoint': 'https://relay.example.com/prefix/',
          }),
          'whitespace token': jsonEncode({...good, 'poll': 'a b'}),
        };
        for (final entry in variants.entries) {
          keyStore.values[SecureRelayConfigStore.storageKey] = entry.value;
          await expectLater(
            store.load(),
            throwsFormatException,
            reason: entry.key,
          );
          // Untouched: load never overwrites the corrupt record.
          expect(
            keyStore.values[SecureRelayConfigStore.storageKey],
            entry.value,
            reason: entry.key,
          );
        }
      },
    );

    test('save over a corrupt record is the explicit recovery', () async {
      keyStore.values[SecureRelayConfigStore.storageKey] = 'corrupt';
      await store.save(_config());
      expect((await store.load())!.tokens.ack, 'ack-token');
    });

    test('unkept write and unkept delete fail loudly', () async {
      keyStore.dropWrites = true;
      await expectLater(store.save(_config()), throwsStateError);
      keyStore.dropWrites = false;
      await store.save(_config());
      keyStore.dropDeletes = true;
      await expectLater(store.clear(), throwsStateError);
    });

    test('loaded config builds a working transport shape', () async {
      await store.save(_config());
      final loaded = (await store.load())!;
      final transport = HttpRelayTransport(
        baseUri: loaded.endpoint,
        tokens: loaded.tokens,
        sender: (request) async {
          expect(request.headers['authorization'], 'Bearer poll-token');
          expect(
            request.uri.toString(),
            'https://relay.example.com/prefix/v1/queues/q1/poll',
          );
          return const RelayHttpResponse(
            status: 200,
            body: '{"contractVersion":"1","messages":[]}',
          );
        },
      );
      expect(await transport.poll('q1'), isEmpty);
    });
  });

  group('RelayConfigScreen', () {
    Widget app(SecureRelayConfigStore store) => MaterialApp(
      locale: const Locale('en'),
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      home: RelayConfigScreen(store: store),
    );

    testWidgets('save persists validated config and says restart applies', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore();
      final store = SecureRelayConfigStore(keyStore);
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();
      final fields = find.byType(TextField);
      expect(fields, findsNWidgets(4));
      await tester.enterText(fields.at(0), 'https://relay.example.com/');
      await tester.enterText(fields.at(1), 'enq');
      await tester.enterText(fields.at(2), 'poll');
      await tester.enterText(fields.at(3), 'ack');
      await tester.tap(find.text('Save relay'));
      await tester.pumpAndSettle();
      expect(
        find.textContaining('will be used when the app restarts'),
        findsOneWidget,
      );
      final loaded = await store.load();
      expect(loaded!.endpoint.toString(), 'https://relay.example.com');
      expect(loaded.tokens.enqueue, 'enq');
      // Token fields stay obscured.
      for (var i = 1; i < 4; i++) {
        expect(tester.widget<TextField>(fields.at(i)).obscureText, isTrue);
      }
    });

    testWidgets('invalid input saves nothing and shows the check notice', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore();
      final store = SecureRelayConfigStore(keyStore);
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();
      final fields = find.byType(TextField);
      await tester.enterText(fields.at(0), 'http://relay.example.com');
      await tester.enterText(fields.at(1), 'enq');
      await tester.enterText(fields.at(2), 'poll');
      await tester.enterText(fields.at(3), 'ack');
      await tester.tap(find.text('Save relay'));
      await tester.pumpAndSettle();
      expect(
        find.textContaining('Check the endpoint and tokens'),
        findsOneWidget,
      );
      expect(keyStore.values, isEmpty);
    });

    testWidgets('corrupt stored config surfaces failure; clear recovers', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore()
        ..values[SecureRelayConfigStore.storageKey] = 'corrupt';
      final store = SecureRelayConfigStore(keyStore);
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();
      expect(find.textContaining('Could not read or save'), findsOneWidget);
      await tester.tap(find.text('Clear relay'));
      await tester.pumpAndSettle();
      await tester.tap(find.widgetWithText(TextButton, 'Clear relay'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Relay cleared'), findsOneWidget);
      expect(keyStore.values, isEmpty);
    });

    testWidgets('startup selects HTTP transport only for a valid config', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore();
      final store = SecureRelayConfigStore(keyStore);
      await store.save(_config());
      ChatController? controller;
      await tester.pumpWidget(
        MajlisApp(
          locale: const Locale('en'),
          relayConfigStore: store,
          onChatControllerLoaded: (c) => controller = c,
        ),
      );
      await tester.pumpAndSettle();
      expect(controller!.transport, isA<HttpRelayTransport>());

      // Corrupt config: labelled loopback, app still enters.
      keyStore.values[SecureRelayConfigStore.storageKey] = 'corrupt';
      controller = null;
      await tester.pumpWidget(
        MajlisApp(
          key: UniqueKey(),
          locale: const Locale('en'),
          relayConfigStore: SecureRelayConfigStore(keyStore),
          onChatControllerLoaded: (c) => controller = c,
        ),
      );
      await tester.pumpAndSettle();
      expect(controller!.transport, isA<LoopbackRelayTransport>());
    });

    testWidgets('clear asks first; cancel and dismiss keep the config', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore();
      final store = SecureRelayConfigStore(keyStore);
      await store.save(_config());
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();

      // Cancel: stored config and prefilled fields untouched.
      await tester.tap(find.text('Clear relay'));
      await tester.pumpAndSettle();
      expect(
        find.textContaining('Remove the stored relay endpoint'),
        findsOneWidget,
      );
      await tester.tap(find.widgetWithText(TextButton, 'Cancel'));
      await tester.pumpAndSettle();
      expect(await store.load(), isNotNull);
      expect(find.textContaining('Relay cleared'), findsNothing);

      // Barrier dismiss: also untouched.
      await tester.tap(find.text('Clear relay'));
      await tester.pumpAndSettle();
      await tester.tapAt(const Offset(10, 10));
      await tester.pumpAndSettle();
      expect(await store.load(), isNotNull);

      // Keyboard-opened: Enter activates the safe default
      // (Cancel), never Clear.
      tester
          .widget<OutlinedButton>(
            find.widgetWithText(OutlinedButton, 'Clear relay'),
          )
          .focusNode!
          .requestFocus();
      await tester.pumpAndSettle();
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pumpAndSettle();
      expect(
        find.textContaining('Remove the stored relay endpoint'),
        findsOneWidget,
      );
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pumpAndSettle();
      expect(await store.load(), isNotNull);
      expect(find.textContaining('Relay cleared'), findsNothing);

      // Confirm: actually cleared, fields emptied.
      await tester.tap(find.text('Clear relay'));
      await tester.pumpAndSettle();
      await tester.tap(find.widgetWithText(TextButton, 'Clear relay'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Relay cleared'), findsOneWidget);
      expect(keyStore.values, isEmpty);
      for (final field in find.byType(TextField).evaluate()) {
        expect((field.widget as TextField).controller!.text, isEmpty);
      }
    });

    testWidgets('Arabic RTL renders relay settings', (tester) async {
      final store = SecureRelayConfigStore(_FakeKeyStore());
      await tester.pumpWidget(
        MaterialApp(
          locale: const Locale('ar'),
          supportedLocales: AppLocalizations.supportedLocales,
          localizationsDelegates: const [
            AppLocalizations.delegate,
            GlobalMaterialLocalizations.delegate,
            GlobalWidgetsLocalizations.delegate,
            GlobalCupertinoLocalizations.delegate,
          ],
          home: RelayConfigScreen(store: store),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('إعدادات المرحّل'), findsOneWidget);
      expect(
        Directionality.of(tester.element(find.byType(ListView))),
        TextDirection.rtl,
      );
    });
  });
}
