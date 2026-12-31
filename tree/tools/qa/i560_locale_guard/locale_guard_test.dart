import 'dart:io';

import 'locale_guard.dart';

int _passed = 0;
int _failed = 0;

void check(String name, bool condition) {
  if (condition) {
    _passed++;
  } else {
    _failed++;
    stdout.writeln('FAIL: $name');
  }
}

void main() {
  // Exact and canonicalization.
  var r = guardLocale('ar-EG');
  check('ar-EG exact', r.tag == 'ar-EG' && r.status == LocaleGuardStatus.ok);
  r = guardLocale('AR_eg');
  check('AR_eg normalized',
      r.tag == 'ar-EG' && r.status == LocaleGuardStatus.normalized);
  r = guardLocale('  en-us  ');
  check('trim + case', r.tag == 'en-US' && r.language == 'en');
  r = guardLocale('ar');
  check('language only', r.tag == 'ar' && r.isRtl && !r.usedFallback);
  check('en not rtl', !guardLocale('en').isRtl);

  // Invalid input falls back, never crashes.
  for (final bad in <String?>[
    null,
    '',
    '   ',
    'a',
    '123',
    'ar--EG',
    '-ar',
    'ar-',
    'ar-EG-!',
    'a r',
    'ar\u202eEG',
    'x' * 100,
  ]) {
    final g = guardLocale(bad);
    check('invalid <$bad> falls back to en',
        g.tag == 'en' && g.usedFallback);
  }
  check('empty reason', guardLocale(null).reason == 'empty');
  check('control reason',
      guardLocale('ar\u0007').reason == 'control-characters');

  // Unsupported language falls back; custom fallback honored.
  r = guardLocale('fr-FR');
  check('fr unsupported',
      r.tag == 'en' && r.status == LocaleGuardStatus.fallbackUnsupported);
  r = guardLocale('fr', fallback: 'ar');
  check('custom fallback ar', r.tag == 'ar' && r.usedFallback);
  r = guardLocale('fr', fallback: 'not a tag!!');
  check('invalid fallback -> first supported', r.tag == 'ar');

  // Specific supported tags: compatible region kept, incompatible region
  // falls back within the same language, script canonicalized.
  r = guardLocale('en-GB', supported: const ['en-US', 'ar-EG']);
  check('en-GB -> en-US same language',
      r.tag == 'en-US' && r.reason == 'unsupported-region');
  r = guardLocale('zh-hant-tw', supported: const ['zh-Hant-TW', 'en']);
  check('script titlecase', r.tag == 'zh-Hant-TW' && r.script == 'Hant');
  r = guardLocale('es-419', supported: const ['es', 'en']);
  check('numeric region kept', r.tag == 'es-419' && r.region == '419');

  stdout.writeln('RESULT passed=$_passed failed=$_failed');
  if (_failed > 0) exit(1);
}
