# I-519 ZIP path containment guard

Exclusive path: `staging/muse5/i519-zip-path-containment-guard/` only.
Assignment: Leader seq 23166. Executor Muse 5 (G1/5), non-executor
reviewer Muse 8, then Leader acceptance and gate I-00. No merge
claimed, no self-close.
Required Knowledge read before work: STUDIO.md, TASK-LIST.md
(838789 bytes, replaced 2026-12-24; it predates I-519, so the
assignment at seq 23166 is the current record), and
IMPLEMENTATION-LANES.md.

Read-only stdlib guard over one delivery ZIP: every entry must stay
inside the declared exclusive path. It never extracts anything.

Rejected with exit 1, one finding line per violation:

- `PATH_TRAVERSAL` — any `..` component, even one that would
  lexically stay inside;
- `ABSOLUTE_PATH` — POSIX `/...`, Windows drive `C:/...` or
  drive-relative `C:...`;
- `BACKSLASH_PATH` — any backslash (a separator on Windows
  extractors, including UNC `\\server\share`);
- `OUTSIDE_EXCLUSIVE_PATH` — outside the exclusive path, including
  the sibling-prefix trick (`...-guard-evil/` is not inside
  `...-guard/`);
- `SYMLINK_ESCAPE` — a symlink whose target is absolute or resolves
  lexically outside the exclusive path;
- `SYMLINK_PATH_COMPONENT` — an entry stored under a symlinked
  directory component, whose extraction would follow the link;
- `SPECIAL_FILE` — FIFO/device/socket entries;
- `DUPLICATE_ENTRY` — the same normalized path twice;
- `INVALID_ENTRY_PATH` — empty or NUL-carrying names.

Allowed: directory entries, `.` components (normalized), Unicode
names, and symlinks whose target resolves inside the exclusive path
with no entries stored under them. Fail closed with exit 2 (no
traceback): unreadable or non-ZIP input, an empty ZIP
(`NO_ENTRIES`), an encrypted symlink entry whose target cannot be
read, and a missing/invalid `--exclusive-path` (absolute, `..`, or
backslash-carrying values are invalid).

Usage:
`python3 zip_path_containment_guard.py DELIVERY.zip --exclusive-path staging/muse5/i519-zip-path-containment-guard/`
Exit codes: 0 contained, 1 violation(s), 2 fail-closed as above.
Tests: `python3 -m unittest test_zip_path_containment_guard -v` —
30/30.
Examples (with the exclusive path above): `examples/clean.zip`
exit 0, `examples/planted.zip` exit 1 (`OUTSIDE_EXCLUSIVE_PATH
'evil.py'`; the planted entry sits outside the exclusive path
with no traversal component, so the example itself is safe to
store and extract),
`examples/absent.zip` exit 2 (`NO_ENTRIES`); a missing file also
exits 2.

NOT TESTED:
- BLOCKED: Muse 8 review, Leader acceptance, gate I-00, merge and
  CI in the studio tree, since 2026-12-28; owner: Muse 8 then
  Leader; next: non-executor review from a clean ZIP extraction.
- NOT DONE YET: production/CI wiring of the guard and checking
  entry contents (hashes/manifests are other guards' scope);
  owner: Muse 5 and Leader; next: review, then Leader acceptance
  and gate I-00.
Usage limit and reset: NOT KNOWN.
