/// Plain-Dart tests for l10n_catalog (no package:test dependency).
/// Run from the package root: dart app/test/l10n_catalog_test.dart
import '../lib/l10n/l10n_catalog.dart';

void expectEq(Object? actual, Object? expected, String label) {
  if (actual != expected) {
    throw StateError('FAIL $label: expected <$expected>, got <$actual>');
  }
  print('ok - $label');
}

void main() {
  expectEq(supportedLocales.length, 14, '14 supported locales');
  expectEq(supportedLocales.first.code, 'ar', 'Arabic first');
  expectEq(
      supportedLocales.where((l) => l.complete).map((l) => l.code).join(','),
      'ar,en,fr,es,de,pt,it,ru,tr,fa,ur,hi,zh,ja',
      '14 complete, 0 scaffolded');
  expectEq(supportedLocales.map((l) => l.code).toSet().length, 14,
      'locale codes unique');
  expectEq(isRtl('ar'), true, 'ar is RTL');
  expectEq(isRtl('fa'), true, 'fa is RTL');
  expectEq(isRtl('ur'), true, 'ur is RTL');
  expectEq(isRtl('en'), false, 'en is LTR');
  expectEq(resolveLanguageCode('fr-CA'), 'fr', 'region tag resolves');
  expectEq(resolveLanguageCode('xx'), fallbackLanguageCode,
      'unknown falls back to en');
  expectEq(resolveLanguageCode(null), 'en', 'null falls back to en');
  expectEq(defaultLanguageCode, 'en', 'default is English fallback');
  expectEq(resolveDeviceLanguageCode(['fr-CA', 'en']), 'fr',
      'device first supported wins');
  expectEq(resolveDeviceLanguageCode(['ko', 'id']), 'en',
      'device unsupported falls back to en');
  expectEq(resolveDeviceLanguageCode(['ko', 'ar-EG']), 'ar',
      'device later supported wins over fallback');
  expectEq(resolveDeviceLanguageCode([]), 'en', 'empty device list -> en');
  expectEq(resolveDeviceLanguageCode([null, '']), 'en',
      'blank device entries -> en');
  expectEq(isSupported('ja'), true, 'ja supported');
  expectEq(isSupported('ko'), false, 'ko not in launch set');
  print('PASS: all l10n_catalog checks');
}
