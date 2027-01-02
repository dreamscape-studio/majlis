import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/outbox.dart';
import 'package:majlis_app/features/chat/replay_guard.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';
import 'package:majlis_app/main.dart';

void main() {
  testWidgets('loaded persistent identity reaches the app home', (
    tester,
  ) async {
    var loads = 0;
    final persistent = DeviceIdentity.generate();
    DeviceIdentity? bound;
    await tester.pumpWidget(
      MajlisApp(
        locale: const Locale('en'),
        identityLoader: () async {
          loads++;
          return persistent;
        },
        onIdentityLoaded: (identity) => bound = identity,
      ),
    );
    await tester.pumpAndSettle();
    expect(loads, 1);
    // The loaded identity itself is bound into the chat
    // controller; discarding it for an ephemeral loopback
    // identity fails here.
    expect(bound?.fingerprint, persistent.fingerprint);
    expect(find.text('Majlis — your team'), findsOneWidget);
  });

  testWidgets('identity load failure shows localized error, retry recovers, '
      'and no ephemeral home is shown meanwhile', (tester) async {
    var attempts = 0;
    await tester.pumpWidget(
      MajlisApp(
        locale: const Locale('en'),
        identityLoader: () async {
          attempts++;
          if (attempts == 1) throw StateError('store unavailable');
          return DeviceIdentity.generate();
        },
      ),
    );
    await tester.pumpAndSettle();
    expect(
      find.text("Could not load this device's identity. Try again."),
      findsOneWidget,
    );
    expect(find.text('Majlis — your team'), findsNothing);

    await tester.tap(find.text('Retry'));
    await tester.pumpAndSettle();
    expect(attempts, 2);
    expect(find.text('Majlis — your team'), findsOneWidget);
  });

  testWidgets('journals load failure shows the storage error, retry '
      'recovers, and the loaded journals are bound', (tester) async {
    var attempts = 0;
    final lines = <String>[];
    final outbox = DurableOutbox((
      read: () => List.of(lines),
      append: (line) async => lines.add(line),
    ));
    final seenLines = <String>[];
    final seenJournal = SeenIdJournal((
      read: () => List.of(seenLines),
      append: (line) async => seenLines.add(line),
      rewrite: (next) async => seenLines
        ..clear()
        ..addAll(next),
    ), (input) => input);
    ChatController? bound;
    await tester.pumpWidget(
      MajlisApp(
        locale: const Locale('en'),
        identityLoader: () async => DeviceIdentity.generate(),
        journalsLoader: () async {
          attempts++;
          if (attempts == 1) throw StateError('journal corrupt');
          return (outbox: outbox, seenJournal: seenJournal);
        },
        onChatControllerLoaded: (controller) => bound = controller,
      ),
    );
    await tester.pumpAndSettle();
    expect(
      find.text("Could not load this device's saved chat data. Try again."),
      findsOneWidget,
    );
    expect(find.text('Majlis — your team'), findsNothing);
    expect(bound, isNull);

    await tester.tap(find.text('Retry'));
    await tester.pumpAndSettle();
    expect(attempts, 2);
    expect(find.text('Majlis — your team'), findsOneWidget);
    // The loaded journals themselves are bound into the chat
    // controller; substituting in-memory journals fails here.
    expect(identical(bound?.outbox, outbox), isTrue);
    expect(identical(bound?.seenJournal, seenJournal), isTrue);
  });
}
