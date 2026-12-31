import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';

// Q61: the resolve-capable repository slice. Resolution must be
// earned by a real pending approval event: unknown ids,
// non-approval events, and repeat resolutions report false and
// change nothing, so the inbox never removes optimistically.

ActivityEvent _event(
  String id, {
  String screenId = 'approvals',
  ActivityKind kind = ActivityKind.approval,
}) => ActivityEvent(
  id: id,
  screenId: screenId,
  kind: kind,
  title: 'title $id',
  actor: 'agent',
  at: DateTime(2026, 12, 31, 12),
);

void main() {
  group('InMemoryActivityRepository resolveDecision', () {
    test('approve removes the event and records the outcome', () async {
      final repo = InMemoryActivityRepository({
        'approvals': [_event('a'), _event('b')],
      });
      final handled = await repo.resolveDecision(
        screenId: 'approvals',
        decisionId: 'a',
        outcome: DecisionOutcome.approved,
      );
      expect(handled, isTrue);
      expect(repo.outcomeOf('a'), DecisionOutcome.approved);
      expect(repo.outcomeOf('b'), isNull);
      final remaining = await repo.load('approvals');
      expect(remaining.map((e) => e.id), ['b']);
    });

    test('reject records rejected, not approved', () async {
      final repo = InMemoryActivityRepository({
        'approvals': [_event('a')],
      });
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.rejected,
        ),
        isTrue,
      );
      expect(repo.outcomeOf('a'), DecisionOutcome.rejected);
      expect(await repo.load('approvals'), isEmpty);
    });

    test('unknown id reports false and changes nothing', () async {
      final repo = InMemoryActivityRepository({
        'approvals': [_event('a')],
      });
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'missing',
          outcome: DecisionOutcome.approved,
        ),
        isFalse,
      );
      expect(repo.outcomeOf('missing'), isNull);
      expect((await repo.load('approvals')).single.id, 'a');
    });

    test('non-approval event cannot be resolved', () async {
      final repo = InMemoryActivityRepository({
        'approvals': [_event('s', kind: ActivityKind.system)],
      });
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 's',
          outcome: DecisionOutcome.approved,
        ),
        isFalse,
      );
      expect(repo.outcomeOf('s'), isNull);
      expect((await repo.load('approvals')).single.id, 's');
    });

    test('second resolution reports false, first outcome stands',
        () async {
      final repo = InMemoryActivityRepository({
        'approvals': [_event('a')],
      });
      await repo.resolveDecision(
        screenId: 'approvals',
        decisionId: 'a',
        outcome: DecisionOutcome.approved,
      );
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.rejected,
        ),
        isFalse,
      );
      expect(repo.outcomeOf('a'), DecisionOutcome.approved);
    });

    test('duplicate copies of the id all leave, other screens stay',
        () async {
      final repo = InMemoryActivityRepository({
        'approvals': [_event('a'), _event('a')],
        'overview': [_event('a', screenId: 'overview')],
      });
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        isTrue,
      );
      expect(await repo.load('approvals'), isEmpty);
      expect((await repo.load('overview')).single.id, 'a');
    });

    test('stub is load-only, never resolve-capable', () {
      const stub = StubActivityRepository(
        title: 'Sample data',
        actor: 'Majlis',
        detail: 'Stub data — not real activity.',
      );
      expect(stub, isNot(isA<DecisionActivityRepository>()));
    });
  });
}
