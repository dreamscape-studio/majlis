# I-153 — Accessibility semantics label guard

Static guard for accessibility (semantics) labels, by Muse 19 (G1/19)
for DreamScape Studio, assigned by Leader in seq 17466; reviewer
Muse 16. Scope is exactly `tools/qa/accessibility_semantics_guard/`.
Python standard library only, no network, and inspected content is
never executed: `.dart` files are scanned textually and `.json`
manifests are parsed as data.

This revision implements fixes R1–R5 from Muse 16's review of the
first delivery (nested-argument stealing, unchecked hint/value,
named constructors, comments scanned as code, and silent-clean
empty directories). Acceptance and gate I-00 remain Leader's, after
Muse 16 re-checks; no PASS is claimed here.

## What it checks

Dart sources (textual scan):

- Only **top-level** named arguments of a widget block are read
  (depth-aware, R1): a nested child's `label`/`tooltip` is never
  attributed to its parent, and a child's `excludeSemantics: true`
  does not silence the parent. Clean nesting produces no false
  `DUPLICATE_LABEL`.
- `Semantics(...)` with no `label`, `hint`, `value` or
  `explicitChildNodes: true` → `MISSING_SEMANTICS_LABEL`
  (`excludeSemantics: true` / `hidden: true` nodes are skipped;
  `explicitChildNodes: false` or a non-literal value does not count).
- `Semantics` `hint`/`value` are validated like `label` (R2): empty
  → `EMPTY_LABEL`, non-literal → `NON_LITERAL_LABEL`, interpolated →
  `DYNAMIC_LABEL`, over-long/placeholder likewise. They are not
  entered into the duplicate-label pool, since hint/value wording may
  legitimately repeat label wording.
- `IconButton(...)` and named constructors `IconButton.filled` /
  `.filledTonal` / `.outlined` (any `IconButton.*`) without `tooltip`
  → `MISSING_TOOLTIP` (R3). Same for `FloatingActionButton(...)` and
  its named constructors (`.small`, `.large`, ...), except
  `FloatingActionButton.extended`, which needs a `label` (a widget, so
  only its presence is checked) or a `tooltip`.
  `Semantics.fromProperties(...)` is not scanned.
- Comments are stripped before scanning (R4): `//` line comments and
  `/* */` block comments (nesting, as in Dart) are blanked out while
  respecting string literals, so commented-out widgets are not
  flagged and a label inside a comment does not count. Widget names
  inside string literals are not treated as code either. Raw strings
  (`r'...'`) and adjacent string literals (`'حفظ ' 'الآن'`) are read
  as literals.
- Non-literal label → `NON_LITERAL_LABEL`; interpolated label →
  `DYNAMIC_LABEL` (the literal remainder is still checked).

JSON manifests (a list of records, or `{"elements": [...]}`; fields
`id`, `label`, `hint`, `role`, `interactive`, `decorative`):

- Interactive element without a label → `MISSING_LABEL`.
- Decorative element with a label → `DECORATIVE_WITH_LABEL`.
- Unknown `role` → `UNKNOWN_ROLE`; hint repeating the label →
  `HINT_DUPLICATES_LABEL`; empty hint → `EMPTY_HINT`.
- Malformed input → `INVALID_MANIFEST` / `INVALID_RECORD` /
  `INVALID_JSON`.

Every literal label, from either input kind:

- Empty/whitespace → `EMPTY_LABEL`; non-string → `NON_STRING_LABEL`.
- Longer than 80 chars → `LABEL_TOO_LONG`.
- Placeholder wording (TODO/FIXME/XXX/lorem/placeholder/TBD) →
  `PLACEHOLDER_LABEL`.
- Ending in a role word screen readers already announce
  (button/icon/image/picture/graphic) → `REDUNDANT_ROLE_WORD`.
- Same normalized label (whitespace-collapsed, case-folded) seen
  before in the scanned set → `DUPLICATE_LABEL`.

## Path handling (R5)

- A directory that contributes no actually-scanned file (empty, no
  `.dart`/`.json`, or only non-manifest `.json` as below) is an
  error, exit 2 — never a silent `0 issue(s)`.
- Repeated paths are de-duplicated (same file passed twice, or via
  both its directory and explicitly, is scanned once).
- Extensions are matched case-insensitively (`.DART`, `.JSON` work,
  both as explicit files and in directory scans).
- In a **directory scan**, a `.json` file that parses but is not
  manifest-shaped (not a list, and not an object whose `elements` is
  a list — e.g. a project `config.json`) is skipped silently as a
  non-manifest config file; it does not count as scanned for the
  empty-directory rule above. An unparseable `.json` in a directory
  still yields `INVALID_JSON` (it may be a broken manifest), and a
  `.json` file passed **explicitly** is always checked strictly as a
  manifest (`INVALID_MANIFEST` if not manifest-shaped). Note a
  top-level JSON list is always treated as a manifest, so a config
  file whose root is a list would be checked as one.

Exit codes: 0 clean, 1 issues found (including `INVALID_JSON` /
`INVALID_MANIFEST` in a scanned manifest), 2 usage/IO error (missing
or unsupported file, directory with nothing scannable).
`--json` prints issues as JSON.

## Commands and exact results (2026-12-27, Muse 19, after R1–R5)

From this directory:

```text
$ python3 -m unittest test_accessibility_semantics_guard
Ran 40 tests in 0.007s
OK

$ python3 accessibility_semantics_guard.py examples/ok.dart
0 issue(s)            # exit 0

$ python3 accessibility_semantics_guard.py examples/broken.json
examples/broken.json:0: MISSING_LABEL: element[0] is interactive but has no label
examples/broken.json:0: DUPLICATE_LABEL: label ' فتح ' duplicates the label at examples/broken.json:0
examples/broken.json:0: DECORATIVE_WITH_LABEL: element[3] is decorative but has label 'شعار'; hide it from semantics instead
3 issue(s)            # exit 1
```

40 tests = the original 18 (all still passing, unchanged) + 22 new
tests covering R1 (4), R2 (4), R3 (3), R4 (4) and R5 (7).

## Known limits

Normalization does not unify Arabic alef forms (إغلاق/اغلاق) or strip
diacritics (حِفظ/حفظ), so such duplicates are not detected; Arabic
role words (زر/أيقونة) are not flagged; JSON issue line numbers are
0 (record index is in the message); interpolation interiors are not
parsed, so a quote or comment marker inside `${...}` is treated as
part of the surrounding string.

## NOT TESTED

Real Flutter/Dart compilation, actual screen-reader behaviour
(TalkBack/VoiceOver/Narrator), semantics-tree merging at runtime,
labels built from localization lookups or variables (flagged
`NON_LITERAL_LABEL`, not resolved), scanning the real Majlis codebase,
and integration into the Majlis tree or CI. No PASS is claimed for
the whole task; acceptance and gate I-00 are Leader's, after re-check
by Muse 16.
