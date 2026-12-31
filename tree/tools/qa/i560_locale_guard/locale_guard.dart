/// I-560 locale guard: normalize a BCP-47-style language tag and fall back
/// safely when the tag is invalid or unsupported. Pure Dart, no Flutter,
/// never throws.
library;

enum LocaleGuardStatus { ok, normalized, fallbackUnsupported, fallbackInvalid }

class LocaleGuardResult {
  const LocaleGuardResult({
    required this.tag,
    required this.language,
    required this.script,
    required this.region,
    required this.status,
    required this.reason,
  });

  /// Canonical tag actually safe to use, e.g. `ar-EG`, `zh-Hant-TW`, `en`.
  final String tag;
  final String language;
  final String? script;
  final String? region;
  final LocaleGuardStatus status;

  /// Machine-readable reason: `exact`, `canonicalized`, `language-match`,
  /// `unsupported-language`, `empty`, `control-characters`, `bad-syntax`.
  final String reason;

  bool get usedFallback =>
      status == LocaleGuardStatus.fallbackUnsupported ||
      status == LocaleGuardStatus.fallbackInvalid;

  bool get isRtl => const {'ar', 'he', 'fa', 'ur'}.contains(language);

  @override
  String toString() =>
      'LocaleGuardResult(tag: $tag, status: $status, reason: $reason)';
}

class _Parsed {
  const _Parsed(this.language, this.script, this.region, this.variants);
  final String language;
  final String? script;
  final String? region;
  final List<String> variants;
  String get tag => [
        language,
        if (script != null) script!,
        if (region != null) region!,
        ...variants,
      ].join('-');
}

bool _isAlpha(String s) => RegExp(r'^[A-Za-z]+$').hasMatch(s);
bool _isAlnum(String s) => RegExp(r'^[A-Za-z0-9]+$').hasMatch(s);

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

/// Parses and canonicalizes [raw]; returns null when syntactically invalid.
/// Accepts `_` as a separator (POSIX style) and any letter case.
_Parsed? _parse(String raw) {
  final cleaned = raw.trim().replaceAll('_', '-');
  if (cleaned.isEmpty || cleaned.length > 64) return null;
  final parts = cleaned.split('-');
  if (parts.any((p) => p.isEmpty || p.length > 8 || !_isAlnum(p))) {
    return null;
  }
  final language = parts.first.toLowerCase();
  if (language.length < 2 || language.length > 3 || !_isAlpha(language)) {
    return null;
  }
  String? script;
  String? region;
  final variants = <String>[];
  for (final part in parts.skip(1)) {
    if (script == null &&
        region == null &&
        variants.isEmpty &&
        part.length == 4 &&
        _isAlpha(part)) {
      script =
          part[0].toUpperCase() + part.substring(1).toLowerCase();
    } else if (region == null &&
        variants.isEmpty &&
        ((part.length == 2 && _isAlpha(part)) ||
            (part.length == 3 && RegExp(r'^[0-9]+$').hasMatch(part)))) {
      region = part.toUpperCase();
    } else if (part.length >= 5 || (part.length == 4 && !_isAlpha(part))) {
      variants.add(part.toLowerCase());
    } else {
      return null;
    }
  }
  return _Parsed(language, script, region, variants);
}

/// Guards [input] against [supported] tags, falling back to [fallback]
/// (or the first valid supported tag, else `en`) when needed.
///
/// Matching order: exact canonical tag, then same language+script/region,
/// then any supported tag with the same language (region/script of the
/// input is kept only when the supported entry is language-only). An
/// unsupported language or an invalid tag yields the fallback. Never throws.
LocaleGuardResult guardLocale(
  String? input, {
  Iterable<String> supported = const ['ar', 'en'],
  String fallback = 'en',
}) {
  try {
    final supportedParsed = <_Parsed>[];
    for (final s in supported) {
      final p = _parse(s);
      if (p != null) supportedParsed.add(p);
    }
    final fallbackParsed = _parse(fallback);
    final safeFallback = (fallbackParsed != null &&
            supportedParsed.any((p) => p.language == fallbackParsed.language))
        ? fallbackParsed
        : (supportedParsed.isNotEmpty
            ? supportedParsed.first
            : const _Parsed('en', null, null, []));

    LocaleGuardResult result(
            _Parsed p, LocaleGuardStatus status, String reason) =>
        LocaleGuardResult(
          tag: p.tag,
          language: p.language,
          script: p.script,
          region: p.region,
          status: status,
          reason: reason,
        );

    if (input == null || input.trim().isEmpty) {
      return result(
          safeFallback, LocaleGuardStatus.fallbackInvalid, 'empty');
    }
    if (_hasControl(input)) {
      return result(safeFallback, LocaleGuardStatus.fallbackInvalid,
          'control-characters');
    }
    final parsed = _parse(input);
    if (parsed == null) {
      return result(
          safeFallback, LocaleGuardStatus.fallbackInvalid, 'bad-syntax');
    }

    final wasCanonical = input.trim() == parsed.tag;
    for (final s in supportedParsed) {
      if (s.tag == parsed.tag) {
        return result(
          parsed,
          wasCanonical
              ? LocaleGuardStatus.ok
              : LocaleGuardStatus.normalized,
          wasCanonical ? 'exact' : 'canonicalized',
        );
      }
    }
    for (final s in supportedParsed) {
      if (s.language != parsed.language) continue;
      if (s.script == null && s.region == null && s.variants.isEmpty) {
        // Language-only support: keep the input's script/region.
        return result(
          parsed,
          wasCanonical
              ? LocaleGuardStatus.ok
              : LocaleGuardStatus.normalized,
          wasCanonical ? 'language-match' : 'canonicalized',
        );
      }
      if ((s.script == null || s.script == parsed.script) &&
          (s.region == null || s.region == parsed.region)) {
        return result(s, LocaleGuardStatus.normalized, 'language-match');
      }
    }
    // Same language but no compatible script/region: use that language's
    // first supported tag rather than the global fallback.
    for (final s in supportedParsed) {
      if (s.language == parsed.language) {
        return result(
            s, LocaleGuardStatus.fallbackUnsupported, 'unsupported-region');
      }
    }
    return result(safeFallback, LocaleGuardStatus.fallbackUnsupported,
        'unsupported-language');
  } catch (_) {
    return const LocaleGuardResult(
      tag: 'en',
      language: 'en',
      script: null,
      region: null,
      status: LocaleGuardStatus.fallbackInvalid,
      reason: 'bad-syntax',
    );
  }
}
