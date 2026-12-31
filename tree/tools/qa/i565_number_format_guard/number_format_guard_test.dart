import 'dart:io';

import 'number_format_guard.dart';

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
  // Separators per language (I-65 table).
  var r = guardFormatNumber(1234567.891, locale: 'en');
  check('en separators', r.text == '1,234,567.89' && !r.usedFallback);
  r = guardFormatNumber(1234567.891, locale: 'de');
  check('de separators', r.text == '1.234.567,89');
  r = guardFormatNumber(1234567.891, locale: 'fr');
  check('fr narrow nbsp', r.text == '1\u202F234\u202F567,89');
  r = guardFormatNumber(1234567.891, locale: 'ru');
  check('ru nbsp', r.text == '1\u00A0234\u00A0567,89');
  r = guardFormatNumber(1234567.891, locale: 'ar');
  check('ar separators', r.text == '1٬234٬567٫89' && r.languageUsed == 'ar');
  r = guardFormatNumber(1234567.891, locale: 'ur');
  check('ur separators', r.text == '1٬234٬567٫89');
  r = guardFormatNumber(1234567.891, locale: 'hi');
  check('hi 3-2 grouping', r.text == '12,34,567.89');
  r = guardFormatNumber(1234567.891, locale: 'ja');
  check('ja separators', r.text == '1,234,567.89');
  check('14 languages listed', numberGuardLanguages.length == 14);
  for (final lang in numberGuardLanguages) {
    final each = guardFormatNumber(1234.5,
        locale: lang, allowProvisionalVariant: true);
    check('language $lang ok', each.status == NumberGuardStatus.ok);
  }

  // Locale parsing and fallback.
  r = guardFormatNumber(1234.5, locale: 'AR_eg');
  check('AR_eg canonical language', r.languageUsed == 'ar' && !r.usedFallback);
  for (final bad in <String?>[null, '', '   ', 'a', '123', 'ar--EG', '-ar']) {
    final each = guardFormatNumber(1234.5, locale: bad);
    check('invalid locale $bad falls back',
        each.languageUsed == 'en' && each.reason == 'invalid-locale');
  }
  r = guardFormatNumber(1234.5, locale: 'xx');
  check('unsupported language',
      r.languageUsed == 'en' && r.reason == 'unsupported-language');
  r = guardFormatNumber(1234.5, locale: 'xx', fallbackLocale: 'de');
  check('custom fallback locale',
      r.languageUsed == 'de' && r.text == '1.234,50');
  r = guardFormatNumber(1234.5, locale: 'xx', fallbackLocale: '!!');
  check('invalid fallback locale -> en', r.languageUsed == 'en');

  // pt/zh variants pending: fall back unless explicitly provisional.
  r = guardFormatNumber(1234.5, locale: 'pt');
  check('pt variant pending',
      r.languageUsed == 'en' && r.reason == 'variant-pending');
  r = guardFormatNumber(1234.5, locale: 'zh');
  check('zh variant pending',
      r.languageUsed == 'en' && r.reason == 'variant-pending');
  r = guardFormatNumber(1234.5, locale: 'pt', allowProvisionalVariant: true);
  check('pt provisional allowed', r.text == '1.234,50' && !r.usedFallback);
  r = guardFormatNumber(1234.5, locale: 'xx', fallbackLocale: 'pt');
  check('pending fallback locale -> en', r.languageUsed == 'en');

  // Invalid values never crash and never print a fake number.
  for (final bad in <num?>[null, double.nan, double.infinity,
      double.negativeInfinity]) {
    final each = guardFormatNumber(bad, locale: 'en');
    check('invalid value $bad',
        each.text == '—' && each.status == NumberGuardStatus.fallbackValue);
  }

  // Boundaries.
  check('zero', guardFormatNumber(0, locale: 'en').text == '0.00');
  check('negative zero', guardFormatNumber(-0.0, locale: 'en').text == '0.00');
  check('rounds to zero, no minus',
      guardFormatNumber(-0.004, locale: 'en').text == '0.00');
  check('rounding crosses group',
      guardFormatNumber(999.999, locale: 'en').text == '1,000.00');
  check('negative', guardFormatNumber(-1234.5, locale: 'en').text == '-1,234.50');
  check('no grouping under 1000',
      guardFormatNumber(999.5, locale: 'en').text == '999.50');
  r = guardFormatNumber(1234.567, locale: 'en', fractionDigits: 0);
  check('fractionDigits 0', r.text == '1,235' && r.fractionDigits == 0);
  r = guardFormatNumber(1.5, locale: 'en', fractionDigits: -3);
  check('fractionDigits clamped low', r.fractionDigits == 0 && r.text == '2');
  r = guardFormatNumber(1.5, locale: 'en', fractionDigits: 99);
  check('fractionDigits clamped high', r.fractionDigits == 10);
  r = guardFormatNumber(1e21, locale: 'en');
  check('scientific magnitude',
      r.reason == 'scientific-magnitude' && r.text.contains('e'));
  check('int value', guardFormatNumber(42, locale: 'en').text == '42.00');

  stdout.writeln('RESULT passed=$_passed failed=$_failed');
  if (_failed > 0) exit(1);
}
