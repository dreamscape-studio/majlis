// DecisionInboxScreen wiring tests (Q23): the caller contract —
// removal only after the resolver succeeds, failure keeps the
// decision queued, in-flight disables actions — plus the
// ActivityEvent adapter. Light widget tests; golden/screenshot
// coverage for the routed screen is owed to the Actions packet
// once the routing + l10n slice lands.
import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity_models.dart';
import 'package:majlis_app/features/design/decision_inbox.dart';
import 'package:majlis_app/features/design/decision_inbox_screen.dart';

const _strings = DecisionInboxStrings(
  title: 'Decisions',
  emptyTitle: 'All clear',
  emptyDetail: 'Nothing is waiting on you.',
  approveLabel: 'Approve',
  rejectLabel: 'Reject',
  urgencyLabels: {
    DecisionUrgency.low: 'Low',
    DecisionUrgency.normal: 'Normal',
    DecisionUrgency.high: 'High',
  },
);

const _decisions = [
  MajlisDecision(
    id: 'd1',
    title: 'Merge the relay fix',
    detail: 'Ready to merge.',
    requestedBy: 'Muse 3',
  ),
  MajlisDecision(
    id: 'd2',
    title: 'Publish the weekly build',
    detail: 'No evidence attached.',
    requestedBy: 'Muse 5',
  ),
];

Widget harness({
  List<MajlisDecision> decisions = _decisions,
  required DecisionResolver onApprove,
  required DecisionResolver onReject,
  void Function(MajlisDecision, Object)? onResolutionError,
}) {
  return MaterialApp(
    home: DecisionInboxScreen(
      initialDecisions: decisions,
      strings: _strings,
      onApprove: onApprove,
      onReject: onReject,
      onResolutionError: onResolutionError,
    ),
  );
}

ActivityEvent event(String id, ActivityKind kind) => ActivityEvent(
      id: id,
      screenId: 'approvals',
      kind: kind,
      title: 'Request $id',
      actor: 'Muse 3',
      at: DateTime(2026, 12, 31),
      detail: 'Detail $id',
    );

void main() {
  group('ActivityEvent adapter', () {
    test('approval events map, other kinds do not', () {
      final mapped = decisionFromActivityEvent(
        event('a1', ActivityKind.approval),
      );
      expect(mapped, isNotNull);
      expect(mapped!.id, 'a1');
      expect(mapped.title, 'Request a1');
      expect(mapped.detail, 'Detail a1');
      expect(mapped.requestedBy, 'Muse 3');
      // Evidence is never invented from an event that has none.
      expect(mapped.evidenceLabel, isNull);
      expect(
        decisionFromActivityEvent(event('m1', ActivityKind.message)),
        isNull,
      );
    });

    test('queue keeps approval order, drops the rest', () {
      final queue = decisionsFromActivityEvents([
        event('a1', ActivityKind.approval),
        event('t1', ActivityKind.task),
        event('a2', ActivityKind.approval),
      ]);
      expect(queue.map((d) => d.id), ['a1', 'a2']);
    });
  });

  group('DecisionInboxScreen resolution contract', () {
    testWidgets('approve removes only after resolver success',
        (tester) async {
      final gate = Completer<bool>();
      await tester.pumpWidget(harness(
        onApprove: (_) => gate.future,
        onReject: (_) async => true,
      ));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('decision-approve-d1')));
      await tester.pump();
      // In flight: the decision is still queued, not removed early.
      expect(find.text('Merge the relay fix'), findsOneWidget);
      gate.complete(true);
      await tester.pumpAndSettle();
      expect(find.text('Merge the relay fix'), findsNothing);
      expect(find.text('Publish the weekly build'), findsOneWidget);
    });

    testWidgets('false result keeps the decision queued', (tester) async {
      await tester.pumpWidget(harness(
        onApprove: (_) async => false,
        onReject: (_) async => false,
      ));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('decision-reject-d2')));
      await tester.pumpAndSettle();
      expect(find.text('Publish the weekly build'), findsOneWidget);
      expect(find.text('Merge the relay fix'), findsOneWidget);
    });

    testWidgets('throwing resolver keeps queue and reports error',
        (tester) async {
      final errors = <String>[];
      await tester.pumpWidget(harness(
        onApprove: (_) async => throw StateError('relay down'),
        onReject: (_) async => true,
        onResolutionError: (d, e) => errors.add('${d.id}:$e'),
      ));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('decision-approve-d1')));
      await tester.pumpAndSettle();
      expect(find.text('Merge the relay fix'), findsOneWidget);
      expect(errors, ['d1:Bad state: relay down']);
    });

    testWidgets('in-flight disables other actions', (tester) async {
      final gate = Completer<bool>();
      var rejectCalls = 0;
      await tester.pumpWidget(harness(
        onApprove: (_) => gate.future,
        onReject: (_) async {
          rejectCalls++;
          return true;
        },
      ));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('decision-approve-d1')));
      await tester.pump();
      await tester.tap(find.byKey(const ValueKey('decision-reject-d2')));
      await tester.pump();
      expect(rejectCalls, 0);
      gate.complete(true);
      await tester.pumpAndSettle();
      // Actions re-enable after resolution settles.
      await tester.tap(find.byKey(const ValueKey('decision-reject-d2')));
      await tester.pumpAndSettle();
      expect(rejectCalls, 1);
      expect(find.text('All clear'), findsOneWidget);
    });

    testWidgets('empty queue shows the honest empty state',
        (tester) async {
      await tester.pumpWidget(harness(
        decisions: const [],
        onApprove: (_) async => true,
        onReject: (_) async => true,
      ));
      await tester.pumpAndSettle();
      expect(find.text('All clear'), findsOneWidget);
      expect(find.text('Approve'), findsNothing);
    });
  });
}
