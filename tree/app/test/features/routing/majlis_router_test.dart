import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:majlis_app/features/activity/activity_models.dart';
import 'package:majlis_app/features/activity/activity_repository.dart';
import 'package:majlis_app/features/activity/durable_activity_repository.dart';
import 'package:majlis_app/features/activity/secure_activity_store.dart';
import 'package:majlis_app/features/security/secure_key_store.dart';
import 'package:majlis_app/features/activity/activity_screen.dart';
import 'package:majlis_app/features/design/decision_inbox_screen.dart';
import 'package:majlis_app/features/knowledge/knowledge_models.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';
import 'package:majlis_app/features/knowledge/knowledge_repository.dart';
import 'package:majlis_app/features/routing/majlis_router.dart';

KnowledgeRepository _repoWithItem() {
  return InMemoryKnowledgeRepository(
    KnowledgeSnapshot(
      items: [
        KnowledgeItem(
          id: 'file-1',
          name: 'خطة مجلس.md',
          kind: KnowledgeKind.document,
          owner: 'القائد',
          sizeBytes: 2048,
          addedAt: DateTime(2026, 12, 27),
        ),
      ],
      usedBytes: 2048,
      totalBytes: 200 * 1024 * 1024,
      fetchedAt: DateTime(2026, 12, 27),
    ),
  );
}

Future<GoRouter> _pump(
  WidgetTester tester, {
  String initialLocation = MajlisRoutes.home,
  ValueNotifier<AppMode>? mode,
  ActivityRepository? activityRepository,
  DecisionResolver? onApproveDecision,
  DecisionResolver? onRejectDecision,
}) async {
  final router = createMajlisRouter(
    knowledgeRepository: _repoWithItem(),
    mode: mode,
    activityRepository: activityRepository,
    onApproveDecision: onApproveDecision,
    onRejectDecision: onRejectDecision,
    initialLocation: initialLocation,
  );
  await tester.pumpWidget(MaterialApp.router(
    locale: const Locale('ar'),
    supportedLocales: const [Locale('ar'), Locale('en')],
    localizationsDelegates: const [
      AppLocalizations.delegate,
      GlobalMaterialLocalizations.delegate,
      GlobalWidgetsLocalizations.delegate,
      GlobalCupertinoLocalizations.delegate,
    ],
    routerConfig: router,
  ));
  await tester.pumpAndSettle();
  return router;
}

void main() {
  testWidgets('home route renders Arabic RTL team home', (tester) async {
    await _pump(tester);
    expect(find.text('مجلس — فريقك'), findsOneWidget);
    expect(find.text('بينفذ'), findsOneWidget);
    final directionality = tester.widget<Directionality>(
      find
          .ancestor(
            of: find.text('مجلس — فريقك'),
            matching: find.byType(Directionality),
          )
          .first,
    );
    expect(directionality.textDirection, TextDirection.rtl);
  });

  testWidgets('home navigates to Knowledge list route', (tester) async {
    await _pump(tester);
    await tester.tap(find.text('المعرفة'));
    await tester.pumpAndSettle();
    expect(find.text('المعرفة والملفات'), findsWidgets);
    expect(find.byType(TextField), findsOneWidget);
  });

  testWidgets('knowledge detail deep link resolves item by id', (tester) async {
    await _pump(
      tester,
      initialLocation: MajlisRoutes.knowledgeDetail('file-1'),
    );
    expect(find.text('خطة مجلس.md'), findsWidgets);
  });

  testWidgets('unknown knowledge id lands on Arabic not-found', (tester) async {
    await _pump(
      tester,
      initialLocation: MajlisRoutes.knowledgeDetail('missing'),
    );
    expect(find.text('الصفحة دي مش موجودة'), findsOneWidget);
  });

  testWidgets('unknown path lands on Arabic not-found, back home works', (
    tester,
  ) async {
    await _pump(tester, initialLocation: '/no-such-page');
    expect(find.text('الصفحة دي مش موجودة'), findsOneWidget);
    await tester.tap(find.text('رجوع للفريق'));
    await tester.pumpAndSettle();
    expect(find.text('مجلس — فريقك'), findsOneWidget);
  });

  testWidgets('Pro route is guarded in Simple mode, opens in Pro mode', (
    tester,
  ) async {
    final mode = ValueNotifier<AppMode>(AppMode.simple);
    final router = await _pump(
      tester,
      initialLocation: MajlisRoutes.pro,
      mode: mode,
    );
    // Guard redirects Simple users to Settings.
    expect(find.text('الإعدادات'), findsOneWidget);
    expect(find.text('أدوات المحترفين'), findsNothing);

    mode.value = AppMode.pro;
    await tester.pumpAndSettle();
    router.go(MajlisRoutes.pro);
    await tester.pumpAndSettle();
    expect(find.text('أدوات المحترفين'), findsOneWidget);
  });

  testWidgets('settings toggle flips Simple to Pro', (tester) async {
    final mode = ValueNotifier<AppMode>(AppMode.simple);
    await _pump(tester, initialLocation: MajlisRoutes.settings, mode: mode);
    expect(find.text('وضع المحترفين'), findsOneWidget);
    await tester.tap(find.byType(Switch));
    await tester.pumpAndSettle();
    expect(mode.value, AppMode.pro);
    expect(find.text('أدوات المحترفين'), findsOneWidget);
  });

  // Q54: /activity/approvals is the decision inbox. With no
  // repository injected the stub emits kind=system only, so the
  // routed screen is the localized empty state — never invented
  // decisions. (The shipped app injects the durable repository,
  // Q112; it likewise starts honestly empty until ingest.)
  testWidgets('approvals route renders DecisionInboxScreen empty state',
      (tester) async {
    await _pump(tester, initialLocation: '/activity/approvals');
    expect(find.byType(DecisionInboxScreen), findsOneWidget);
    expect(find.byType(ActivityScreen), findsNothing);
    expect(find.text('القرارات'), findsOneWidget);
    expect(find.text('كل شيء منجز'), findsOneWidget);
  });

  List<ActivityEvent> approvalsEvents() => [
        ActivityEvent(
          id: 'a1',
          screenId: 'approvals',
          kind: ActivityKind.approval,
          title: 'اعتماد خطة الدمج',
          actor: 'القائد',
          at: DateTime(2026, 12, 31),
          detail: 'جاهزة للدمج',
        ),
        ActivityEvent(
          id: 's1',
          screenId: 'approvals',
          kind: ActivityKind.system,
          title: 'حدث نظام',
          actor: 'مجلس',
          at: DateTime(2026, 12, 31, 1),
        ),
      ];

  InMemoryActivityRepository approvalsRepo() =>
      InMemoryActivityRepository({'approvals': approvalsEvents()});

  testWidgets(
      'approvals route queues approval events only; load-only '
      'repository approve keeps the decision queued', (tester) async {
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: _LoadOnlyActivityRepository(approvalsEvents()),
    );
    expect(find.text('اعتماد خطة الدمج'), findsOneWidget);
    expect(find.text('حدث نظام'), findsNothing);
    // No resolve-capable repository and no explicit resolver: the
    // default resolver reports false, so tapping approve must not
    // remove the decision (no fake resolution).
    await tester.tap(find.byKey(const ValueKey('decision-approve-a1')));
    await tester.pumpAndSettle();
    expect(find.text('اعتماد خطة الدمج'), findsOneWidget);
    expect(find.text('كل شيء منجز'), findsNothing);
  });

  // Q69: an injected DecisionActivityRepository auto-supplies the
  // approve/reject resolvers when none are passed explicitly.
  testWidgets(
      'injected decision repository auto-supplies approve: removal '
      'only after it reports true', (tester) async {
    final repository = approvalsRepo();
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: repository,
    );
    await tester.tap(find.byKey(const ValueKey('decision-approve-a1')));
    await tester.pumpAndSettle();
    expect(find.text('اعتماد خطة الدمج'), findsNothing);
    expect(find.text('كل شيء منجز'), findsOneWidget);
    // The repository really settled it, not just the screen.
    expect(repository.outcomeOf('a1'), DecisionOutcome.approved);
    final remaining = await repository.load('approvals');
    expect(remaining.map((event) => event.id), ['s1']);
  });

  testWidgets('injected decision repository auto-supplies reject',
      (tester) async {
    final repository = approvalsRepo();
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: repository,
    );
    await tester.tap(find.byKey(const ValueKey('decision-reject-a1')));
    await tester.pumpAndSettle();
    expect(find.text('اعتماد خطة الدمج'), findsNothing);
    expect(find.text('كل شيء منجز'), findsOneWidget);
    expect(repository.outcomeOf('a1'), DecisionOutcome.rejected);
  });

  // Q112: the shipped-default shape — DurableActivityRepository
  // over SecureActivityStore over the (namespaced) key store,
  // dotted key — auto-resolves through the router, and the
  // settlement survives a restart-reopen over the same store.
  testWidgets(
      'durable secure-backed repository auto-resolves approve and '
      'the outcome survives reopen', (tester) async {
    final backend = _FakeKeyStore();
    DurableActivityRepository durableRepo() => DurableActivityRepository(
          SecureActivityStore(NamespacedKeyStore(backend)),
          storageKey: SecureActivityStore.storageKey,
        );
    final repository = durableRepo();
    for (final event in approvalsEvents()) {
      expect(await repository.record(event), isTrue);
    }
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: repository,
    );
    await tester.tap(find.byKey(const ValueKey('decision-approve-a1')));
    await tester.pumpAndSettle();
    expect(find.text('اعتماد خطة الدمج'), findsNothing);
    expect(find.text('كل شيء منجز'), findsOneWidget);
    expect(repository.outcomeOf('a1'), DecisionOutcome.approved);
    // Restart-reopen: a fresh repository over the same secure
    // store still sees the outcome and the settled absence.
    final reopened = durableRepo();
    await reopened.open();
    expect(reopened.outcomeOf('a1'), DecisionOutcome.approved);
    final remaining = await reopened.load('approvals');
    expect(remaining.map((event) => event.id), ['s1']);
    expect(backend.values.keys, ['majlis.activity.v1']);
  });

  testWidgets(
      'auto-supplied resolver keeps decision queued while the '
      'repository has not yet reported true', (tester) async {
    final gate = Completer<bool>();
    final repository = _FakeDecisionActivityRepository(
      events: approvalsEvents(),
      onResolve: (_) => gate.future,
    );
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: repository,
    );
    await tester.tap(find.byKey(const ValueKey('decision-approve-a1')));
    await tester.pump();
    // Still in flight: no optimistic removal.
    expect(find.text('اعتماد خطة الدمج'), findsOneWidget);
    expect(repository.resolveCalls, [DecisionOutcome.approved]);
    gate.complete(true);
    await tester.pumpAndSettle();
    expect(find.text('اعتماد خطة الدمج'), findsNothing);
    expect(find.text('كل شيء منجز'), findsOneWidget);
  });

  testWidgets(
      'auto-supplied resolver reporting false keeps the decision '
      'queued', (tester) async {
    final repository = _FakeDecisionActivityRepository(
      events: approvalsEvents(),
      onResolve: (_) async => false,
    );
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: repository,
    );
    await tester.tap(find.byKey(const ValueKey('decision-approve-a1')));
    await tester.pumpAndSettle();
    expect(repository.resolveCalls, [DecisionOutcome.approved]);
    expect(find.text('اعتماد خطة الدمج'), findsOneWidget);
    expect(find.text('كل شيء منجز'), findsNothing);
    expect(repository.outcomeOf('a1'), isNull);
  });

  testWidgets(
      'auto-supplied resolver throwing keeps the decision queued',
      (tester) async {
    final repository = _FakeDecisionActivityRepository(
      events: approvalsEvents(),
      onResolve: (_) async => throw StateError('relay down'),
    );
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: repository,
    );
    await tester.tap(find.byKey(const ValueKey('decision-reject-a1')));
    await tester.pumpAndSettle();
    expect(repository.resolveCalls, [DecisionOutcome.rejected]);
    expect(find.text('اعتماد خطة الدمج'), findsOneWidget);
    expect(find.text('كل شيء منجز'), findsNothing);
    expect(repository.outcomeOf('a1'), isNull);
  });

  testWidgets('explicit resolver wins over the auto-supplied one',
      (tester) async {
    final repository = approvalsRepo();
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: repository,
      onApproveDecision: (_) async => false,
    );
    await tester.tap(find.byKey(const ValueKey('decision-approve-a1')));
    await tester.pumpAndSettle();
    // Explicit false keeps it queued and the repository is untouched.
    expect(find.text('اعتماد خطة الدمج'), findsOneWidget);
    expect(repository.outcomeOf('a1'), isNull);
  });

  testWidgets('approvals route removes decision after resolver success',
      (tester) async {
    await _pump(
      tester,
      initialLocation: '/activity/approvals',
      activityRepository: approvalsRepo(),
      onApproveDecision: (_) async => true,
    );
    await tester.tap(find.byKey(const ValueKey('decision-approve-a1')));
    await tester.pumpAndSettle();
    expect(find.text('اعتماد خطة الدمج'), findsNothing);
    expect(find.text('كل شيء منجز'), findsOneWidget);
  });

  testWidgets('other activity routes still render ActivityScreen',
      (tester) async {
    await _pump(tester, initialLocation: '/activity/tasks');
    expect(find.byType(ActivityScreen), findsOneWidget);
    expect(find.byType(DecisionInboxScreen), findsNothing);
  });
}

/// Load-only source: deliberately not a [DecisionActivityRepository],
/// so the router must not auto-supply resolvers for it (Q69).
class _LoadOnlyActivityRepository implements ActivityRepository {
  const _LoadOnlyActivityRepository(this.events);

  final List<ActivityEvent> events;

  @override
  Future<List<ActivityEvent>> load(String screenId) async => events;
}

/// Resolve-capable fake whose settlement is scripted per test
/// (true / false / throw / gated); records every outcome asked for
/// and never records an outcome itself.
class _FakeDecisionActivityRepository
    implements DecisionActivityRepository {
  _FakeDecisionActivityRepository({
    required this.events,
    required this.onResolve,
  });

  final List<ActivityEvent> events;
  final Future<bool> Function(DecisionOutcome outcome) onResolve;
  final List<DecisionOutcome> resolveCalls = [];

  @override
  Future<List<ActivityEvent>> load(String screenId) async => events;

  @override
  Future<bool> resolveDecision({
    required String screenId,
    required String decisionId,
    required DecisionOutcome outcome,
  }) {
    resolveCalls.add(outcome);
    return onResolve(outcome);
  }

  @override
  DecisionOutcome? outcomeOf(String decisionId) => null;
}

/// Raw KeyStore double behind the real NamespacedKeyStore rules,
/// for the Q112 durable-default router test.
class _FakeKeyStore implements KeyStore {
  final Map<String, String> values = {};

  @override
  Future<void> write(String key, String value) async => values[key] = value;

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> delete(String key) async => values.remove(key);

  @override
  Future<bool> contains(String key) async => values.containsKey(key);
}
