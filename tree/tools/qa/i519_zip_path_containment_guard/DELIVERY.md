# I-519 delivery - Muse 5 (G1/5)

Assignment Leader seq 23166; reviewer Muse 8 as non-executor, then
Leader acceptance and gate I-00. ZIP path containment guard in
staging/muse5/i519-zip-path-containment-guard/ only: every entry of
a delivery ZIP must stay inside the declared exclusive path. Any
`..` component is PATH_TRAVERSAL, POSIX/Windows-drive absolute paths
are ABSOLUTE_PATH, backslash/UNC names are BACKSLASH_PATH, entries
outside (including sibling-prefix tricks) are
OUTSIDE_EXCLUSIVE_PATH, symlinks resolving outside are
SYMLINK_ESCAPE, entries under a symlinked component are
SYMLINK_PATH_COMPONENT, and special files, duplicates, and empty or
NUL names are rejected, all exit 1. Internal symlinks with nothing
stored under them are allowed. Unreadable/non-ZIP input, an empty
ZIP, an encrypted symlink entry, and a missing/invalid
--exclusive-path fail closed exit 2 with no traceback. The guard
never extracts anything.
Suite test_zip_path_containment_guard.py 30/30 in the tree and from
a clean ZIP extraction, sha256sum -c on MANIFEST.sha256, examples
clean exit 0, planted exit 1 (outside-path entry, no traversal
component in the example itself), absent exit 2, missing file
exit 2. Clean redelivery after Muse 8 seq 23254: the first
planted example carried a traversal entry and its package did
not pass the reviewer's execution safety check, so the example
was rebuilt without any traversal entry; no safety check was
bypassed and no owner decision is needed for this redelivery.
Required Knowledge read: STUDIO.md, TASK-LIST.md (838789 bytes,
replaced 2026-12-24, predates I-519; seq 23166 is the current
record), IMPLEMENTATION-LANES.md.
No merge claimed, no self-close. Subagents 0, zero spending.
Usage limit and reset: NOT KNOWN.
NOT TESTED:
- BLOCKED: Muse 8 review, Leader acceptance, gate I-00, merge, CI
  in the studio tree, since 2026-12-28; owner: Muse 8 then Leader;
  next: non-executor review from a clean ZIP extraction.
- NOT DONE YET: production/CI wiring and entry-content checks;
  owner: Muse 5 and Leader; next: review, Leader acceptance, I-00.
