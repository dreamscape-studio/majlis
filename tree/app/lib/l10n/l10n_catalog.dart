/// Majlis localization foundation (I-03).
///
/// Pure Dart, no Flutter import, so it can be unit-tested with a plain
/// Dart SDK and reused by the Flutter layer (which maps [LocaleInfo.code]
/// to `Locale` and reads the ARB catalogs in `arb/`).
///
/// All 14 launch catalogs are complete for the current string set
/// (slice 2 added fr/es/de/pt; slice 3 added it/ru/tr/fa; slice 4 added
/// ur/hi/zh/ja). No scaffold locales remain; the fallback below still
/// covers unsupported requested languages (see tools/l10n checker).
library;

class LocaleInfo {
  const LocaleInfo(this.code, this.englishName, this.nativeName,
      {this.rtl = false, this.complete = false});

  /// BCP-47 language code, matching the ARB file suffix (app_<code>.arb).
  final String code;
  final String englishName;
  final String nativeName;

  /// True for right-to-left scripts (ar, fa, ur in this set).
  final bool rtl;

  /// True when the catalog is complete; all 14 launch locales are
  /// complete as of slice 4 (ur/hi/zh/ja).
  final bool complete;
}

/// The 14 launch locales, Arabic first (Arabic-first product).
const List<LocaleInfo> supportedLocales = [
  LocaleInfo('ar', 'Arabic', 'العربية', rtl: true, complete: true),
  LocaleInfo('en', 'English', 'English', complete: true),
  LocaleInfo('fr', 'French', 'Français', complete: true),
  LocaleInfo('es', 'Spanish', 'Español', complete: true),
  LocaleInfo('de', 'German', 'Deutsch', complete: true),
  LocaleInfo('pt', 'Portuguese', 'Português', complete: true),
  LocaleInfo('it', 'Italian', 'Italiano', complete: true),
  LocaleInfo('ru', 'Russian', 'Русский', complete: true),
  LocaleInfo('tr', 'Turkish', 'Türkçe', complete: true),
  LocaleInfo('fa', 'Persian', 'فارسی', rtl: true, complete: true),
  LocaleInfo('ur', 'Urdu', 'اردو', rtl: true, complete: true),
  LocaleInfo('hi', 'Hindi', 'हिन्दी', complete: true),
  LocaleInfo('zh', 'Chinese', '中文', complete: true),
  LocaleInfo('ja', 'Japanese', '日本語', complete: true),
];

/// Language unsupported requested codes fall back to.
const String fallbackLanguageCode = 'en';

/// Default UI language (Arabic-first).
const String defaultLanguageCode = 'ar';

LocaleInfo? localeByCode(String code) {
  final normalized = code.toLowerCase().split(RegExp('[-_]')).first;
  for (final locale in supportedLocales) {
    if (locale.code == normalized) return locale;
  }
  return null;
}

bool isSupported(String code) => localeByCode(code) != null;

bool isRtl(String code) => localeByCode(code)?.rtl ?? false;

/// Resolves a requested language to the catalog that should serve it:
/// the locale itself when supported, otherwise the fallback.
String resolveLanguageCode(String? requested) {
  if (requested == null || requested.isEmpty) return defaultLanguageCode;
  return localeByCode(requested)?.code ?? fallbackLanguageCode;
}
