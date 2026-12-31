// Unused-key audit wiring (2026-12-31): statusOnline/statusBusy/
// waiting announce the home presence dots (color-only before) and
// simpleMode/proMode name the current mode in the settings toggle
// semantics. The other 31 dead foundation keys were removed from all
// 14 catalogs (210 -> 179); tools/l10n/check_unused_keys.py gates it.
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('presence + mode strings l10n', () {
    test('originals preserved exactly', () {
      final en = lookupAppLocalizations(const Locale('en'));
      expect(en.statusOnline, 'Online');
      expect(en.statusBusy, 'Busy');
      expect(en.waiting, 'Waiting');
      expect(en.simpleMode, 'Simple');
      expect(en.proMode, 'Pro');
      final ar = lookupAppLocalizations(const Locale('ar'));
      expect(ar.statusOnline, 'متصل');
      expect(ar.statusBusy, 'مشغول');
      expect(ar.waiting, 'في الانتظار');
      expect(ar.simpleMode, 'بسيط');
      expect(ar.proMode, 'احترافي');
    });

    test('all 14 locales carry all five keys', () {
      const codes = [
        'ar', 'en', 'fr', 'es', 'de', 'pt', 'it',
        'ru', 'tr', 'fa', 'ur', 'hi', 'zh', 'ja',
      ];
      for (final code in codes) {
        final l10n = lookupAppLocalizations(Locale(code));
        expect(l10n.statusOnline, isNotEmpty, reason: code);
        expect(l10n.statusBusy, isNotEmpty, reason: code);
        expect(l10n.waiting, isNotEmpty, reason: code);
        expect(l10n.simpleMode, isNotEmpty, reason: code);
        expect(l10n.proMode, isNotEmpty, reason: code);
      }
    });
  });
}
