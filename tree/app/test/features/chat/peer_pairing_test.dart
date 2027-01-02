import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/http_relay_transport.dart';
import 'package:majlis_app/features/chat/peer_pairing_screen.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';
import 'package:majlis_app/features/chat/secure_peer_pairing_store.dart';
import 'package:majlis_app/features/chat/secure_relay_config_store.dart';
import 'package:majlis_app/features/security/secure_key_store.dart';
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

DeviceIdentity _identity(int seed) => DeviceIdentity.fromPrivateKey(
  Uint8List.fromList(List.generate(32, (i) => (seed + i * 7) % 256)),
);

void main() {
  final me = _identity(3);
  final peer = _identity(91);

  group('PeerPairing.validated', () {
    test('round-trips a pairing code and derives the peer queue', () {
      final pairing = PeerPairing.validated(
        pairingCodeFor(peer.publicKeyB64),
        ownPublicKeyB64: me.publicKeyB64,
      );
      expect(pairing.publicKeyB64, peer.publicKeyB64);
      expect(pairing.fingerprint, peer.fingerprint);
      expect(pairing.peerQueue, deviceQueueName(peer.fingerprint));
      // Surrounding paste whitespace is tolerated.
      expect(
        PeerPairing.validated(
          '  ${pairingCodeFor(peer.publicKeyB64)}\n',
          ownPublicKeyB64: me.publicKeyB64,
        ).fingerprint,
        peer.fingerprint,
      );
    });

    test('rejects tampered fingerprint, own code, malformed codes', () {
      final good = pairingCodeFor(peer.publicKeyB64);
      final tampered = good.replaceRange(
        good.length - 1,
        good.length,
        good.endsWith('0') ? '1' : '0',
      );
      for (final code in [
        tampered,
        pairingCodeFor(me.publicKeyB64), // own code
        peer.publicKeyB64, // bare key, no prefix/fingerprint
        'majlis-pair-v1:${peer.publicKeyB64}',
        'majlis-pair-v2:${peer.publicKeyB64}:${peer.fingerprint}',
        'majlis-pair-v1:not*base64:${peer.fingerprint}',
        // Non-canonical: padded base64url.
        'majlis-pair-v1:${peer.publicKeyB64}=:${peer.fingerprint}',
        '',
      ]) {
        expect(
          () => PeerPairing.validated(code, ownPublicKeyB64: me.publicKeyB64),
          throwsFormatException,
          reason: code,
        );
      }
    });

    test('rejects non-canonical key aliases (top-bit and u+p)', () {
      // The ladder masks bit 255 and reduces mod p, so these
      // byte strings are the same effective keys with different
      // fingerprints/queues. An alias of OWN key must not bypass
      // the own-code refusal; a peer alias would black-hole mail.
      String codeFor(Uint8List raw) =>
          'majlis-pair-v1:${b64UrlEncode(raw)}:${fingerprintOf(raw)}';
      final ownAlias = Uint8List.fromList(me.publicKey)..[31] |= 0x80;
      expect(
        () => PeerPairing.validated(
          codeFor(ownAlias),
          ownPublicKeyB64: me.publicKeyB64,
        ),
        throwsFormatException,
      );
      // u + p alias of the peer key (still 32 bytes, bit 255 clear
      // or not — either way non-canonical).
      var u = BigInt.zero;
      for (var i = 31; i >= 0; i--) {
        u = (u << 8) | BigInt.from(peer.publicKey[i]);
      }
      var aliased = u + ((BigInt.one << 255) - BigInt.from(19));
      final peerAlias = Uint8List(32);
      for (var i = 0; i < 32; i++) {
        peerAlias[i] = (aliased & BigInt.from(0xff)).toInt();
        aliased >>= 8;
      }
      expect(
        () => PeerPairing.validated(
          codeFor(peerAlias),
          ownPublicKeyB64: me.publicKeyB64,
        ),
        throwsFormatException,
      );
      // pairingCodeFor refuses to mint an alias code too.
      expect(
        () => pairingCodeFor(b64UrlEncode(ownAlias)),
        throwsFormatException,
      );
    });

    test('queue name format is pinned literally for interop', () {
      // Both devices derive queue names independently; the format
      // is a wire contract, not an implementation detail.
      expect(
        deviceQueueName(peer.fingerprint),
        'device-${peer.fingerprint.substring(0, 16)}',
      );
      expect(
        RegExp(r'^device-[0-9a-f]{16}$')
            .hasMatch(deviceQueueName(peer.fingerprint)),
        isTrue,
      );
    });

    test('rejects a low-order public key even with matching fingerprint', () {
      // All-zero X25519 public key: agreement always fails.
      final zeroKey = b64UrlEncode(Uint8List(32));
      final code = 'majlis-pair-v1:$zeroKey:${fingerprintOf(Uint8List(32))}';
      expect(
        () => PeerPairing.validated(code, ownPublicKeyB64: me.publicKeyB64),
        throwsFormatException,
      );
    });
  });

  group('SecurePeerPairingStore', () {
    test('save/load/clear round-trip; absent is null', () async {
      final keyStore = _FakeKeyStore();
      final store = SecurePeerPairingStore(keyStore);
      expect(await store.load(ownPublicKeyB64: me.publicKeyB64), isNull);
      await store.save(
        PeerPairing.validated(
          pairingCodeFor(peer.publicKeyB64),
          ownPublicKeyB64: me.publicKeyB64,
        ),
      );
      final loaded = await store.load(ownPublicKeyB64: me.publicKeyB64);
      expect(loaded!.publicKeyB64, peer.publicKeyB64);
      expect(loaded.fingerprint, peer.fingerprint);
      await store.clear();
      expect(await store.load(ownPublicKeyB64: me.publicKeyB64), isNull);
      expect(keyStore.values, isEmpty);
    });

    test('corrupt records throw and are never treated as absent', () async {
      for (final corrupt in [
        'corrupt',
        jsonEncode({
          'v': 2,
          'publicKey': peer.publicKeyB64,
          'fingerprint': peer.fingerprint,
        }),
        jsonEncode({'v': 1, 'publicKey': peer.publicKeyB64}),
        jsonEncode({
          'v': 1,
          'publicKey': peer.publicKeyB64,
          'fingerprint': peer.fingerprint,
          'extra': true,
        }),
        // Fingerprint does not match the key.
        jsonEncode({
          'v': 1,
          'publicKey': peer.publicKeyB64,
          'fingerprint': me.fingerprint,
        }),
        // Stored self-pairing.
        jsonEncode({
          'v': 1,
          'publicKey': me.publicKeyB64,
          'fingerprint': me.fingerprint,
        }),
        // Stored alias of the own key (bit 255 set).
        jsonEncode({
          'v': 1,
          'publicKey': b64UrlEncode(
            Uint8List.fromList(me.publicKey)..[31] |= 0x80,
          ),
          'fingerprint': fingerprintOf(
            Uint8List.fromList(me.publicKey)..[31] |= 0x80,
          ),
        }),
      ]) {
        final keyStore = _FakeKeyStore()
          ..values[SecurePeerPairingStore.storageKey] = corrupt;
        final store = SecurePeerPairingStore(keyStore);
        await expectLater(
          store.load(ownPublicKeyB64: me.publicKeyB64),
          throwsFormatException,
          reason: corrupt,
        );
        // Untouched: load never rewrites what it cannot parse.
        expect(keyStore.values[SecurePeerPairingStore.storageKey], corrupt);
      }
    });

    test('unkept write/delete are caught by read-back', () async {
      final keyStore = _FakeKeyStore()..dropWrites = true;
      final store = SecurePeerPairingStore(keyStore);
      await expectLater(
        store.save(
          PeerPairing.validated(
            pairingCodeFor(peer.publicKeyB64),
            ownPublicKeyB64: me.publicKeyB64,
          ),
        ),
        throwsStateError,
      );
      keyStore.dropWrites = false;
      await store.save(
        PeerPairing.validated(
          pairingCodeFor(peer.publicKeyB64),
          ownPublicKeyB64: me.publicKeyB64,
        ),
      );
      keyStore.dropDeletes = true;
      await expectLater(store.clear(), throwsStateError);
    });
  });

  group('PeerPairingScreen', () {
    Widget app(
      SecurePeerPairingStore store, {
      Locale locale = const Locale('en'),
    }) => MaterialApp(
      locale: locale,
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      home: PeerPairingScreen(
        store: store,
        ownPublicKeyB64: me.publicKeyB64,
        ownFingerprint: me.fingerprint,
      ),
    );

    testWidgets('shows own code; saving a peer code persists it', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore();
      final store = SecurePeerPairingStore(keyStore);
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();
      expect(find.text(pairingCodeFor(me.publicKeyB64)), findsOneWidget);
      await tester.enterText(
        find.byType(TextField),
        pairingCodeFor(peer.publicKeyB64),
      );
      await tester.tap(find.text('Pair peer'));
      await tester.pumpAndSettle();
      // Conditional: peer chat also needs a configured relay,
      // so the saved note must not promise it unconditionally.
      expect(
        find.textContaining(
          'peer chat will be used if your relay is configured',
        ),
        findsOneWidget,
      );
      final loaded = await store.load(ownPublicKeyB64: me.publicKeyB64);
      expect(loaded!.fingerprint, peer.fingerprint);
    });

    testWidgets('own code and garbage save nothing', (tester) async {
      final keyStore = _FakeKeyStore();
      final store = SecurePeerPairingStore(keyStore);
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();
      for (final code in [pairingCodeFor(me.publicKeyB64), 'hello']) {
        await tester.enterText(find.byType(TextField), code);
        await tester.tap(find.text('Pair peer'));
        await tester.pumpAndSettle();
        expect(find.textContaining('Check the pairing code'), findsOneWidget);
        expect(keyStore.values, isEmpty);
      }
    });

    testWidgets('corrupt stored pairing surfaces failure; clear recovers', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore()
        ..values[SecurePeerPairingStore.storageKey] = 'corrupt';
      final store = SecurePeerPairingStore(keyStore);
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();
      expect(find.textContaining('Could not read or save'), findsOneWidget);
      await tester.tap(find.text('Remove pairing'));
      await tester.pumpAndSettle();
      await tester.tap(find.widgetWithText(TextButton, 'Remove pairing'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Pairing removed'), findsOneWidget);
      expect(keyStore.values, isEmpty);
    });

    testWidgets('remove asks first; cancel keeps the pairing', (tester) async {
      final keyStore = _FakeKeyStore();
      final store = SecurePeerPairingStore(keyStore);
      await store.save(
        PeerPairing.validated(
          pairingCodeFor(peer.publicKeyB64),
          ownPublicKeyB64: me.publicKeyB64,
        ),
      );
      await tester.pumpWidget(app(store));
      await tester.pumpAndSettle();

      await tester.scrollUntilVisible(
        find.text('Remove pairing'),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.tap(find.text('Remove pairing'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Remove the stored pairing'), findsOneWidget);
      await tester.tap(find.widgetWithText(TextButton, 'Cancel'));
      await tester.pumpAndSettle();
      expect(await store.load(ownPublicKeyB64: me.publicKeyB64), isNotNull);
      expect(find.textContaining('Pairing removed'), findsNothing);

      // Barrier dismiss: also untouched.
      await tester.scrollUntilVisible(
        find.text('Remove pairing'),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.tap(find.text('Remove pairing'));
      await tester.pumpAndSettle();
      await tester.tapAt(const Offset(10, 10));
      await tester.pumpAndSettle();
      expect(await store.load(ownPublicKeyB64: me.publicKeyB64), isNotNull);

      // Keyboard-opened: Enter activates Cancel, never Remove.
      await tester.scrollUntilVisible(
        find.text('Remove pairing'),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      tester
          .widget<OutlinedButton>(
            find.widgetWithText(OutlinedButton, 'Remove pairing'),
          )
          .focusNode!
          .requestFocus();
      await tester.pumpAndSettle();
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pumpAndSettle();
      expect(find.textContaining('Remove the stored pairing'), findsOneWidget);
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pumpAndSettle();
      expect(await store.load(ownPublicKeyB64: me.publicKeyB64), isNotNull);
      expect(find.textContaining('Pairing removed'), findsNothing);

      await tester.scrollUntilVisible(
        find.text('Remove pairing'),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.tap(find.text('Remove pairing'));
      await tester.pumpAndSettle();
      await tester.tap(find.widgetWithText(TextButton, 'Remove pairing'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Pairing removed'), findsOneWidget);
      expect(keyStore.values, isEmpty);
    });

    testWidgets('Arabic RTL renders pairing settings', (tester) async {
      final store = SecurePeerPairingStore(_FakeKeyStore());
      await tester.pumpWidget(app(store, locale: const Locale('ar')));
      await tester.pumpAndSettle();
      expect(find.text('اقتران الطرف الآخر'), findsWidgets);
      expect(
        Directionality.of(tester.element(find.byType(ListView))),
        TextDirection.rtl,
      );
    });
  });

  group('startup peer selection', () {
    Future<ChatController?> boot(
      WidgetTester tester,
      _FakeKeyStore keyStore, {
      required bool withRelay,
      required bool withPairing,
    }) async {
      if (withRelay) {
        await SecureRelayConfigStore(keyStore).save(
          RelayConfig.validated(
            endpoint: 'https://relay.example.com',
            enqueueToken: 'enq',
            pollToken: 'poll',
            ackToken: 'ack',
          ),
        );
      }
      if (withPairing) {
        await SecurePeerPairingStore(keyStore).save(
          PeerPairing.validated(
            pairingCodeFor(peer.publicKeyB64),
            ownPublicKeyB64: me.publicKeyB64,
          ),
        );
      }
      ChatController? controller;
      await tester.pumpWidget(
        MajlisApp(
          key: UniqueKey(),
          locale: const Locale('en'),
          identityLoader: () async => me,
          relayConfigStore: SecureRelayConfigStore(keyStore),
          peerPairingStore: SecurePeerPairingStore(keyStore),
          onChatControllerLoaded: (c) => controller = c,
        ),
      );
      await tester.pumpAndSettle();
      return controller;
    }

    testWidgets('pairing + relay builds peer chat with derived queues', (
      tester,
    ) async {
      final controller = await boot(
        tester,
        _FakeKeyStore(),
        withRelay: true,
        withPairing: true,
      );
      expect(controller!.transport, isA<HttpRelayTransport>());
      expect(controller.peerPublicKeyB64, peer.publicKeyB64);
      expect(controller.myQueue, deviceQueueName(me.fingerprint));
      expect(controller.peerQueue, deviceQueueName(peer.fingerprint));
    });

    testWidgets('pairing without relay stays labelled self-chat', (
      tester,
    ) async {
      final controller = await boot(
        tester,
        _FakeKeyStore(),
        withRelay: false,
        withPairing: true,
      );
      expect(controller!.transport, isA<LoopbackRelayTransport>());
      expect(controller.peerPublicKeyB64, me.publicKeyB64);
      expect(controller.myQueue, controller.peerQueue);
    });

    testWidgets('relay without pairing stays self-addressed', (tester) async {
      final controller = await boot(
        tester,
        _FakeKeyStore(),
        withRelay: true,
        withPairing: false,
      );
      expect(controller!.transport, isA<HttpRelayTransport>());
      expect(controller.peerPublicKeyB64, me.publicKeyB64);
      expect(controller.myQueue, controller.peerQueue);
    });

    testWidgets('corrupt pairing stays self-chat, app still enters', (
      tester,
    ) async {
      final keyStore = _FakeKeyStore()
        ..values[SecurePeerPairingStore.storageKey] = 'corrupt';
      final controller = await boot(
        tester,
        keyStore,
        withRelay: true,
        withPairing: false,
      );
      expect(controller!.peerPublicKeyB64, me.publicKeyB64);
      expect(controller.myQueue, controller.peerQueue);
    });
  });

  group('two-party exchange over derived queues', () {
    test('paired controllers exchange sealed messages both ways', () async {
      final relay = LoopbackRelayTransport();
      ChatController side(DeviceIdentity self, DeviceIdentity other) =>
          ChatController(
            transport: relay,
            identity: self,
            peerPublicKeyB64: other.publicKeyB64,
            myQueue: deviceQueueName(self.fingerprint),
            peerQueue: deviceQueueName(other.fingerprint),
          );
      final a = side(me, peer);
      final b = side(peer, me);
      await a.send('مرحبا من الطرف الأول');
      final received = await b.poll();
      expect(received.single.text, 'مرحبا من الطرف الأول');
      expect(received.single.direction, ChatDirection.incoming);
      await b.send('reply from peer');
      final back = await a.poll();
      expect(back.single.text, 'reply from peer');
    });
  });
}
