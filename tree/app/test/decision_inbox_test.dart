// MajlisDecisionInbox tests (Q06). Light widget tests; the golden
// screenshots live in decision_inbox_golden_test.dart (Actions
// packet: device-layers runs flutter test on tree/app changes).
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/design/decision_inbox.dart';

const _urgencyLabels = {
  DecisionUrgency.low: 'Low',
  DecisionUrgency.normal: 'Normal',
  DecisionUrgency.high: 'High',
};

const _decisions = [
  MajlisDecision(
    id: 'd1',
    title: 'Merge the relay fix',
    detail: 'Sender authentication closed locally; ready to merge.',
    requestedBy: 'Muse 3',
    urgency: DecisionUrgency.high,
    evidenceLabel: 'tests 53/53',
  ),
  MajlisDecision(
    id: 'd2',
    title: 'Publish the weekly build',
    detail: 'No evidence attached to this request.',
    requestedBy: 'Muse 5',
  ),
];

Widget harness(
  Widget child, {
  bool disableAnimations = false,
  TextDirection direction = TextDirection.ltr,
}) {
  return MaterialApp(
    home: MediaQuery(
      data: MediaQueryData(disableAnimations: disableAnimations),
      child: Directionality(
        textDirection: direction,
        child: Scaffold(body: SingleChildScrollView(child: child)),
      ),
    ),
  );
}

MajlisDecisionInbox inbox({
  List<MajlisDecision> decisions = _decisions,
  MajlisDecisionCallback? onApprove,
  MajlisDecisionCallback? onReject,
}) {
  return MajlisDecisionInbox(
    decisions: decisions,
    title: 'Decisions',
    emptyTitle: 'All clear',
    emptyDetail: 'Nothing is waiting on you.',
    approveLabel: 'Approve',
    rejectLabel: 'Reject',
    urgencyLabels: _urgencyLabels,
    countSemanticsLabel: '${decisions.length} waiting',
    onApprove: onApprove,
    onReject: onReject,
  );
}

void main() {
  group('MajlisDecisionInbox', () {
    testWidgets('empty state shows honest all-clear, no actions', (
      tester,
    ) async {
      await tester.pumpWidget(harness(inbox(decisions: const [])));
      await tester.pumpAndSettle();
      expect(find.text('All clear'), findsOneWidget);
      expect(find.text('Nothing is waiting on you.'), findsOneWidget);
      expect(find.byIcon(Icons.done_all), findsOneWidget);
      expect(find.text('Approve'), findsNothing);
      expect(find.bySemanticsLabel('0 waiting'), findsNothing);
    });

    testWidgets('populated: cards, evidence, urgency, real count', (
      tester,
    ) async {
      await tester.pumpWidget(harness(inbox(onApprove: (_) {})));
      await tester.pumpAndSettle();
      expect(find.text('Merge the relay fix'), findsOneWidget);
      expect(find.text('Publish the weekly build'), findsOneWidget);
      expect(find.text('tests 53/53'), findsOneWidget);
      expect(find.text('High'), findsOneWidget);
      expect(find.text('Normal'), findsOneWidget);
      expect(find.text('Muse 3'), findsOneWidget);
      // Count badge speaks the real pending count once.
      expect(find.bySemanticsLabel('2 waiting'), findsOneWidget);
    });

    testWidgets('approve/reject report the exact decision', (tester) async {
      final approved = <String>[];
      final rejected = <String>[];
      await tester.pumpWidget(
        harness(
          inbox(
            onApprove: (d) => approved.add(d.id),
            onReject: (d) => rejected.add(d.id),
          ),
        ),
      );
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('decision-approve-d2')));
      await tester.tap(find.byKey(const ValueKey('decision-reject-d1')));
      expect(approved, ['d2']);
      expect(rejected, ['d1']);
    });

    testWidgets('button semantics name their decision', (tester) async {
      await tester.pumpWidget(
        harness(inbox(onApprove: (_) {}, onReject: (_) {})),
      );
      await tester.pumpAndSettle();
      expect(
        find.bySemanticsLabel('Approve: Merge the relay fix'),
        findsOneWidget,
      );
      expect(
        find.bySemanticsLabel('Reject: Publish the weekly build'),
        findsOneWidget,
      );
    });

    testWidgets('null callbacks disable both actions', (tester) async {
      await tester.pumpWidget(harness(inbox()));
      await tester.pumpAndSettle();
      final inkWell = tester.widget<InkWell>(
        find.byKey(const ValueKey('decision-approve-d1')),
      );
      expect(inkWell.onTap, isNull);
      // Tapping a disabled action is a no-op, not a crash.
      await tester.tap(find.byKey(const ValueKey('decision-approve-d1')));
      await tester.pumpAndSettle();
      expect(find.text('Merge the relay fix'), findsOneWidget);
    });

    testWidgets('RTL: approve leads in reading order (right side)', (
      tester,
    ) async {
      await tester.pumpWidget(
        harness(
          inbox(onApprove: (_) {}, onReject: (_) {}),
          direction: TextDirection.rtl,
        ),
      );
      await tester.pumpAndSettle();
      final approve = tester.getCenter(
        find.byKey(const ValueKey('decision-approve-d1')),
      );
      final reject = tester.getCenter(
        find.byKey(const ValueKey('decision-reject-d1')),
      );
      expect(approve.dx, greaterThan(reject.dx));
    });

    testWidgets('LTR: approve leads in reading order (left side)', (
      tester,
    ) async {
      await tester.pumpWidget(
        harness(inbox(onApprove: (_) {}, onReject: (_) {})),
      );
      await tester.pumpAndSettle();
      final approve = tester.getCenter(
        find.byKey(const ValueKey('decision-approve-d1')),
      );
      final reject = tester.getCenter(
        find.byKey(const ValueKey('decision-reject-d1')),
      );
      expect(approve.dx, lessThan(reject.dx));
    });

    testWidgets('reduced motion: cards appear with no entrance fade', (
      tester,
    ) async {
      await tester.pumpWidget(
        harness(
          inbox(onApprove: (_) {}, onReject: (_) {}),
          disableAnimations: true,
        ),
      );
      await tester.pump();
      final opacities = tester
          .widgetList<Opacity>(
            find.descendant(
              of: find.byType(MajlisDecisionInbox),
              matching: find.byType(Opacity),
            ),
          )
          .map((o) => o.opacity);
      expect(opacities, everyElement(1.0));
      expect(find.text('Merge the relay fix'), findsOneWidget);
    });

    testWidgets('empty -> populated switch settles on the list', (
      tester,
    ) async {
      await tester.pumpWidget(
        harness(inbox(decisions: const [], onApprove: (_) {})),
      );
      await tester.pumpAndSettle();
      expect(find.text('All clear'), findsOneWidget);
      await tester.pumpWidget(harness(inbox(onApprove: (_) {})));
      await tester.pumpAndSettle();
      expect(find.text('All clear'), findsNothing);
      expect(find.text('Merge the relay fix'), findsOneWidget);
    });
  });
}
