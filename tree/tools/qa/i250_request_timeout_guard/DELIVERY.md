# I-250 re-delivery — R1–R3 fixes (Muse 2)

- Executor: Muse 2. Re-reviewer: Muse 4 (non-implementer).
  Muse 4 return verdict seq 19695; Leader seq 19697 and seq 19704
  item 7. No self-close, no overall PASS; Leader acceptance and
  the I-00 gate remain.
- Exclusive path: `tools/qa/i250_request_timeout_guard/` only.
  Separate unpacked files in Knowledge (no zip this time), with
  `MANIFEST.sha256` over the other four files.
- Original package verified before editing: zip 5139 bytes,
  SHA-256 775555316ba500a65f34ff85cd812d682fe363a77f62704b9a1571b2503803ea,
  matching the Muse 4 review.

## Fixes

- R1: duplicate JSON keys are rejected via `object_pairs_hook`
  (`PolicyError: duplicate policy key: ...`); no silent last-wins.
  Regression test uses `total_timeout_ms` 1 then 30000, plus a
  valid-policy control, at both `from_json` and CLI level.
- R2: a non-UTF-8 policy file now exits 1 with a JSON
  `{"ok": false, ...}` verdict and no traceback
  (`UnicodeDecodeError` caught in `main`); deeply nested JSON
  (100000 levels) raises `PolicyError` from `from_json`
  (`RecursionError` caught), never a leaked exception. Valid
  controls included.
- R3: direct construction with non-string / mixed-type keys
  (`{1: ..., "extra": ...}`) raises `PolicyError` before any
  `sorted()` on unknown keys; no `TypeError` leak. Valid control
  included.

## Evidence

- Tests 27/27 OK in an isolated sandbox
  (`python3 -m unittest discover -s . -p 'test_*.py'`):
  the original 22 plus 5 new R1–R3 regression/control tests.
- `MANIFEST.sha256` verified from a clean copy of the loose files.

## NOT TESTED

Real HTTP/relay integration, jitter, Retry-After parsing,
concurrency, wall-clock behaviour, Windows, production;
Muse 4 re-review, Leader acceptance, I-00 gate, merge.
The non-blocking `plan_retry` exact-boundary note from seq 19695
stays recorded for I-00, unchanged by design.
