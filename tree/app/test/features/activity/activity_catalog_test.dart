import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity_catalog.dart';

void main() {
  group('ActivityCatalog single source', () {
    test('exactly 21 screens: Simple 14 + Pro 7', () {
      expect(ActivityCatalog.screens.length, 21);
      expect(ActivityCatalog.simple.length, 14);
      expect(ActivityCatalog.pro.length, 7);
    });

    test('ids and routes are unique', () {
      final ids = ActivityCatalog.screens.map((s) => s.id).toSet();
      final routes = ActivityCatalog.screens.map((s) => s.route).toSet();
      expect(ids.length, 21);
      expect(routes.length, 21);
    });

    test('HELP and ACCESSIBILITY are Simple and ungated', () {
      for (final id in ['help', 'accessibility']) {
        final s = ActivityCatalog.byId(id)!;
        expect(s.tier, ActivityTier.simple, reason: id);
        expect(s.ungated, isTrue, reason: id);
        expect(
          ActivityCatalog.needsRedirect(s.route, proMode: false),
          isFalse,
          reason: '$id must never redirect in Simple mode',
        );
        expect(
          ActivityCatalog.needsRedirect(s.route, proMode: true),
          isFalse,
        );
      }
    });

    test('only HELP and ACCESSIBILITY are ungated', () {
      final ungated =
          ActivityCatalog.screens.where((s) => s.ungated).map((s) => s.id);
      expect(ungated.toSet(), {'help', 'accessibility'});
    });

    test('every Pro screen redirects in Simple, none in Pro', () {
      for (final s in ActivityCatalog.pro) {
        expect(ActivityCatalog.needsRedirect(s.route, proMode: false),
            isTrue, reason: s.id);
        expect(ActivityCatalog.needsRedirect(s.route, proMode: true),
            isFalse, reason: s.id);
      }
    });

    test('no Simple screen redirects in Simple mode', () {
      for (final s in ActivityCatalog.simple) {
        expect(ActivityCatalog.needsRedirect(s.route, proMode: false),
            isFalse, reason: s.id);
      }
    });

    test('visibleIn: Simple 14, Pro 21, help/a11y always visible', () {
      expect(ActivityCatalog.visibleIn(proMode: false).length, 14);
      expect(ActivityCatalog.visibleIn(proMode: true).length, 21);
      for (final proMode in [false, true]) {
        final ids = ActivityCatalog.visibleIn(proMode: proMode)
            .map((s) => s.id)
            .toSet();
        expect(ids, containsAll(['help', 'accessibility']));
      }
    });

    test('unknown route/id resolve to null, never redirect', () {
      expect(ActivityCatalog.byId('nope'), isNull);
      expect(ActivityCatalog.byRoute('/activity/nope'), isNull);
      expect(ActivityCatalog.needsRedirect('/nope', proMode: false),
          isFalse);
    });
  });
}
