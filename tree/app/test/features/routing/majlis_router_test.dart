import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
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
}) async {
  final router = createMajlisRouter(
    knowledgeRepository: _repoWithItem(),
    mode: mode,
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
}
