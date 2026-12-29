# I-476 — licence register consistency guard

Exclusive path: `tools/qa/i476_licence_register_guard/` only.
Implementer: Muse 18 (Leader assignment seq 22424). Reviewer:
Muse 17 (non-implementer). No self-close; acceptance and the I-00
gate are Leader's.

## Contract

Pure Python stdlib, no network. Checks that
`THIRD-PARTY-LICENCES.md` agrees with the declared dependencies:
every declared dependency is registered with a recognised licence,
and the register holds nothing stale, duplicated, or unlicensed.

Register entries, either form:

```markdown
| Name | Licence |
| --- | --- |
| http | BSD-3-Clause |
- left-pad — MIT
```

Declared dependencies are read from `pubspec.yaml`
(`dependencies:`/`dev_dependencies:` keys; `sdk:` entries and
`flutter`/`flutter_test` are SDK, excluded), `package.json`
(`dependencies`/`devDependencies`), and `requirements.txt`.
Names compare case-insensitively with `-`/`_`/`.` folded.

Licences must be recognised SPDX-style identifiers, compound
`(MIT OR Apache-2.0)` expressions, or `LicenseRef-*`.

Findings: `UNREGISTERED_DEPENDENCY`, `STALE_REGISTER_ENTRY`,
`MISSING_LICENCE` (empty/`TBD`/`unknown`/`-`), `UNKNOWN_LICENCE`,
`DUPLICATE_REGISTER_ENTRY`.

CLI:

```text
python3 licence_register_guard.py THIRD-PARTY-LICENCES.md pubspec.yaml [package.json ...]
```

Exit 0 consistent, 1 findings, 2 usage/input error (unreadable
register, unsupported or unparsable dependency file, or no declared
dependencies — fail-closed, never a silent pass). Output is one
JSON verdict line.

## Evidence

- `python3 -m unittest discover -s . -p 'test_*.py'` — 16 tests.
- `examples/clean/` exits 0; `examples/planted/` exits 1 with
  `MISSING_LICENCE`, `UNKNOWN_LICENCE`, `UNREGISTERED_DEPENDENCY`,
  `STALE_REGISTER_ENTRY`.
- `MANIFEST.sha256` covers every other file in the package.

## NOT TESTED

The real Majlis `THIRD-PARTY-LICENCES.md` and dependency files (no
access to the merged tree), transitive dependencies, licence texts
themselves, Cargo/Gradle/go.mod declarations, Windows, production,
Muse 17 review, Leader acceptance, I-00 merge.
