/// Plain-main tests: `dart test/status_tokens_test.dart`
import '../status_tokens.dart';

int _passed = 0;
int _failed = 0;

void check(String name, bool condition) {
  if (condition) {
    _passed++;
    print('PASS $name');
  } else {
    _failed++;
    print('FAIL $name');
  }
}

void main() {
  check('four-kinds', StatusTokens.all.length == 4);
  check(
      'label-keys-unique',
      StatusTokens.all.values.map((t) => t.labelKey).toSet().length == 4);
  check(
      'icon-shapes-unique',
      StatusTokens.all.values.map((t) => t.iconShape).toSet().length == 4);

  // Contrast: every status foreground >= 4.5:1 on both declared surfaces
  // of its mode; gold focus accent >= 3:1 (non-text) on both.
  for (final t in StatusTokens.all.values) {
    check('${t.kind.name}-light-surface',
        contrastRatio(t.lightForegroundArgb, StatusSurfaces.lightSurfaceArgb) >= 4.5);
    check('${t.kind.name}-light-paper',
        contrastRatio(t.lightForegroundArgb, StatusSurfaces.lightPaperArgb) >= 4.5);
    check('${t.kind.name}-dark-card',
        contrastRatio(t.darkForegroundArgb, StatusSurfaces.darkSurfaceArgb) >= 4.5);
    check('${t.kind.name}-dark-paper',
        contrastRatio(t.darkForegroundArgb, StatusSurfaces.darkPaperArgb) >= 4.5);
  }
  check('focus-light',
      contrastRatio(StatusSurfaces.lightAccentArgb, StatusSurfaces.lightPaperArgb) >= 3);
  check('focus-dark',
      contrastRatio(StatusSurfaces.darkAccentArgb, StatusSurfaces.darkSurfaceArgb) >= 3);
  check(
      'warning-not-gold',
      StatusTokens.of(StatusKind.warning).lightForegroundArgb !=
              StatusSurfaces.lightAccentArgb &&
          StatusTokens.of(StatusKind.warning).darkForegroundArgb !=
              StatusSurfaces.darkAccentArgb);

  // 14 languages, RTL ar/ur only.
  check('locales-14', StatusLocales.supported.length == 14 &&
      StatusLocales.supported.toSet().length == 14);
  check('rtl-ar-ur',
      StatusLocales.supported.where(StatusLocales.isRtl).join(',') == 'ar,ur');
  check('line-height-ar-tallest',
      StatusLocales.lineHeightFactor('ar') > StatusLocales.lineHeightFactor('hi') &&
          StatusLocales.lineHeightFactor('hi') >
              StatusLocales.lineHeightFactor('en'));

  // Text scaling: font uncapped, padding/icon capped, stacking at 130%+.
  final base = resolveStatusLayout(
      textScale: 1, availableWidth: 390, localeCode: 'en');
  final big = resolveStatusLayout(
      textScale: 2, availableWidth: 390, localeCode: 'ar');
  check('font-scales-200', big.fontSize == 28);
  check('padding-capped', big.horizontalPadding <= 20 && big.verticalPadding <= 16);
  check('icon-capped', big.iconSize <= 28);
  check('stacked-at-200', big.stacked && !base.stacked);
  check('stacked-narrow',
      resolveStatusLayout(textScale: 1, availableWidth: 300, localeCode: 'de')
          .stacked);
  check('wrap-no-ellipsis', big.allowWrap && big.maxLines == null);
  check('min-height-grows', big.minHeight > base.minHeight);
  check('invalid-scale-fallback',
      resolveStatusLayout(textScale: double.nan, availableWidth: 390, localeCode: 'en')
              .fontSize ==
          14);
  check('locale-region-normalised',
      StatusLocales.isRtl('ar-EG') && StatusLocales.lineHeightFactor('ur-PK') == 1.7);

  print('RESULT passed=$_passed failed=$_failed');
  if (_failed > 0) throw StateError('$_failed test(s) failed');
}
