/// I-565 number-format guard: format a number with the thousands and
/// decimal separators of one of the fourteen UI languages, falling back
/// safely when the value or locale is invalid. Pure Dart, no Flutter,
/// never throws.
///
/// Separator table follows the I-65 contract. The pt/zh regional variants
/// are still PENDING, so both fall back unless the caller explicitly
/// passes `allowProvisionalVariant: true` (tests/previews only).
/// Digits stay ASCII in this slice; only separators (and hi grouping)
/// are localized. Digit-set conversion (ar/ur) is NOT done here.
library;

enum NumberGuardStatus { ok, fallbackLocale, fallbackValue }

class NumberGuardResult {
  const NumberGuardResult({
    required this.text,
    required this.languageUsed,
    required this.status,
    required this.reason,
    required this.groupSeparator,
    required this.decimalSeparator,
    required this.fractionDigits,
  });

  /// Formatted number, or `—` when the value itself is invalid.
  final String text;

  /// Language whose separators were actually applied (e.g. `ar`, `en`).
  final String languageUsed;
  final NumberGuardStatus status;

  /// Machine-readable reason: `ok`, `invalid-locale`,
  /// `unsupported-language`, `variant-pending`, `invalid-value`,
  /// `scientific-magnitude`.
  final String reason;
  final String groupSeparator;
  final String decimalSeparator;

  /// Fraction digits actually used, after clamping to 0..10.
  final int fractionDigits;

  bool get usedFallback => status != NumberGuardStatus.ok;

  @override
  String toString() =>
      'NumberGuardResult(text: $text, languageUsed: $languageUsed, '
      'status: $status, reason: $reason)';
}

class _Spec {
  const _Spec(this.decimal, this.group, this.groupSizes,
      {this.variantPending = false});
  final String decimal;
  final String group;

  /// Group sizes from the right; the last size repeats (hi: [3, 2]).
  final List<int> groupSizes;
  final bool variantPending;
}

/// The fourteen UI languages (I-65 table, separators only).
const Map<String, _Spec> _specs = {
  'ar': _Spec('٫', '٬', [3]),
  'en': _Spec('.', ',', [3]),
  'es': _Spec(',', '.', [3]),
  // Provisional only; pt-PT vs pt-BR variant NOT decided.
  'pt': _Spec(',', '.', [3], variantPending: true),
  'fr': _Spec(',', '\u202F', [3]),
  'de': _Spec(',', '.', [3]),
  'hi': _Spec('.', ',', [3, 2]),
  'ur': _Spec('٫', '٬', [3]),
  'id': _Spec(',', '.', [3]),
  'tr': _Spec(',', '.', [3]),
  // Provisional only; zh-Hans vs zh-Hant variant NOT decided.
  'zh': _Spec('.', ',', [3], variantPending: true),
  'ja': _Spec('.', ',', [3]),
  'ko': _Spec('.', ',', [3]),
  'ru': _Spec(',', '\u00A0', [3]),
};

/// Languages this guard knows, in I-65 order.
const List<String> numberGuardLanguages = [
  'ar', 'en', 'es', 'pt', 'fr', 'de', 'hi',
  'ur', 'id', 'tr', 'zh', 'ja', 'ko', 'ru',
];

bool _hasControl(String s) {
  for (final r in s.runes) {
    if (r < 0x20 ||
        r == 0x7f ||
        (r >= 0x80 && r <= 0x9f) ||
        r == 0xfeff ||
        (r >= 0x202a && r <= 0x202e) ||
        (r >= 0x2066 && r <= 0x2069)) {
      return true;
    }
  }
  return false;
}

/// Extracts a valid language subtag from [raw] (`AR_eg` -> `ar`), or null
/// when the tag is syntactically invalid.
String? _languageOf(String? raw) {
  if (raw == null || _hasControl(raw)) return null;
  final cleaned = raw.trim().replaceAll('_', '-');
  if (cleaned.isEmpty || cleaned.length > 64) return null;
  final parts = cleaned.split('-');
  if (parts.any((p) => p.isEmpty || p.length > 8)) return null;
  final language = parts.first.toLowerCase();
  if (!RegExp(r'^[a-z]{2,3}$').hasMatch(language)) return null;
  for (final part in parts.skip(1)) {
    if (!RegExp(r'^[A-Za-z0-9]+$').hasMatch(part)) return null;
  }
  return language;
}

String _groupInteger(String digits, _Spec spec) {
  if (digits.length <= spec.groupSizes.first) return digits;
  final chunks = <String>[];
  var end = digits.length;
  var sizeIndex = 0;
  while (end > 0) {
    final size = spec.groupSizes[
        sizeIndex < spec.groupSizes.length ? sizeIndex : spec.groupSizes.length - 1];
    final start = end - size < 0 ? 0 : end - size;
    chunks.add(digits.substring(start, end));
    end = start;
    sizeIndex++;
  }
  return chunks.reversed.join(spec.group);
}

/// Formats [value] for [locale], never throwing.
///
/// - Invalid value (null, NaN, infinite): text `—`,
///   [NumberGuardStatus.fallbackValue], reason `invalid-value`.
/// - Invalid/unsupported locale, or pt/zh without
///   [allowProvisionalVariant]: [fallbackLocale]'s separators (itself
///   guarded; ultimate fallback `en`), status
///   [NumberGuardStatus.fallbackLocale].
/// - |value| >= 1e21: scientific notation as-is, reason
///   `scientific-magnitude`, separators not applied.
/// - [fractionDigits] is clamped to 0..10. Negative zero prints as zero.
NumberGuardResult guardFormatNumber(
  num? value, {
  String? locale,
  int fractionDigits = 2,
  bool allowProvisionalVariant = false,
  String fallbackLocale = 'en',
}) {
  final digits = fractionDigits.clamp(0, 10).toInt();

  // Resolve the language whose separators will actually be used.
  var language = _languageOf(locale);
  var status = NumberGuardStatus.ok;
  var reason = 'ok';
  if (language == null) {
    status = NumberGuardStatus.fallbackLocale;
    reason = 'invalid-locale';
  } else if (!_specs.containsKey(language)) {
    status = NumberGuardStatus.fallbackLocale;
    reason = 'unsupported-language';
    language = null;
  } else if (_specs[language]!.variantPending && !allowProvisionalVariant) {
    status = NumberGuardStatus.fallbackLocale;
    reason = 'variant-pending';
    language = null;
  }
  if (language == null) {
    final fb = _languageOf(fallbackLocale);
    language = (fb != null &&
            _specs.containsKey(fb) &&
            (!_specs[fb]!.variantPending || allowProvisionalVariant))
        ? fb
        : 'en';
  }
  final spec = _specs[language]!;

  NumberGuardResult result(String text, NumberGuardStatus s, String r) =>
      NumberGuardResult(
        text: text,
        languageUsed: language!,
        status: s,
        reason: r,
        groupSeparator: spec.group,
        decimalSeparator: spec.decimal,
        fractionDigits: digits,
      );

  try {
    if (value == null || value.isNaN || value.isInfinite) {
      return result('—', NumberGuardStatus.fallbackValue, 'invalid-value');
    }
    if (value.abs() >= 1e21) {
      return result(value.toString(), status, 'scientific-magnitude');
    }
    final fixed = value.toStringAsFixed(digits);
    final negative = fixed.startsWith('-');
    final unsigned = negative ? fixed.substring(1) : fixed;
    final dot = unsigned.indexOf('.');
    final intPart = dot < 0 ? unsigned : unsigned.substring(0, dot);
    final fracPart = dot < 0 ? '' : unsigned.substring(dot + 1);
    final isZero = intPart.split('').every((c) => c == '0') &&
        fracPart.split('').every((c) => c == '0');
    final buffer = StringBuffer();
    if (negative && !isZero) buffer.write('-');
    buffer.write(_groupInteger(intPart, spec));
    if (digits > 0) {
      buffer.write(spec.decimal);
      buffer.write(fracPart);
    }
    return result(buffer.toString(), status, reason);
  } catch (_) {
    return result('—', NumberGuardStatus.fallbackValue, 'invalid-value');
  }
}
