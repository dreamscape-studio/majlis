# Release gate (i18n / RTL / a11y / screenshot matrix / CI shape)

Lane4 strengthening audit, 2026-12-30. Stdlib Python, no spend.

## Run

```sh
python3 tree/tools/release_gate/check_release_gate.py .           # hard checks
python3 tree/tools/release_gate/check_release_gate.py . --strict  # + named blockers fail
python3 tree/tools/release_gate/check_release_gate.py . --checklist
python3 -m unittest tree/tools/release_gate/test_release_gate.py  # planted-bug tests
```

Hard checks (exit 1): 14-locale ARB key parity/no-empty, RTL set exactly
{ar, fa, ur} in `l10n_catalog.dart`, every `IconButton` in `tree/app/lib`
has a `tooltip:` (accessible name), screenshot matrix spec
(`screenshot_matrix.json`, 144 cells) covers all RTL locales + a
small-phone size + textScale 2.0 and declared goldens exist, CI workflow
still has all 4 device-layer jobs.

Named BLOCKERs (printed always, fail only under `--strict`): l10n checker
and BUILD-FACTS gate not run in CI, this gate not in CI, workflow paths
filter `tree/app/**` only, ARB catalogs not wired into the app
(no `flutter_localizations`, no MaterialApp locale/delegates, router
hardcodes RTL). Flip CI to `--strict` when locale wiring lands; until
then the blockers are visible on every run, never silently passed.

## CI snippet (not applied: workflow push needs workflow permission)

Add to `.github/workflows/device-layers.yml` — a Linux job, and widen
the paths filter to `tree/tools/**` + `.github/workflows/**`:

```yaml
  release-gate:
    name: i18n/RTL/a11y release gate (Linux)
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - name: l10n coverage (ICU/CLDR)
        run: python3 tree/tools/l10n/check_coverage.py tree/app/lib/l10n/arb
      - name: BUILD-FACTS stale-claim gate
        run: python3 tree/tools/build_facts.py tree check tree/BUILD-FACTS.md
      - name: Release gate + planted tests
        run: |
          python3 -m unittest tree/tools/release_gate/test_release_gate.py
          python3 tree/tools/release_gate/check_release_gate.py .
```

Note: adding this job makes the `ci:` blockers for l10n/BUILD-FACTS/
release-gate clear themselves; the paths-filter and locale-wiring
blockers remain until those land.

## Companion Dart test

`tree/app/test/a11y_rtl_matrix_test.dart` — real-app home, RTL asserted,
no-overflow at 320x568 and 430x932 x textScale 1.0/2.0, plus
androidTapTarget/labeledTapTarget/textContrast guidelines. It found and
now guards: muted-text contrast 3.65:1 (WCAG AA needs 4.5) and
large-text overflow in 3 home rows + nav labels.
