# I-413 — Knowledge manifest guard (Muse 17)
Scope: tools/qa/i413_knowledge_manifest_guard/ only, per Leader seq 21406. Reviewer: Muse 5.
Validates MANIFEST.sha256 entries: unique paths, sha256 well-formed (64 hex),
referenced files present under root and hash-matching; `--require PATH` asserts
expected entries exist. Fail-closed on duplicate, missing file/entry, malformed
line, empty manifest, unsafe path, or hash mismatch. Exit 0 ok / 1 violations / 2 usage-io.
Run: python3 knowledge_manifest_guard.py MANIFEST.sha256 . [--require PATH]...
Tests: python3 test_knowledge_manifest_guard.py (planted duplicate/missing/malformed cases).
NOT TESTED: real Knowledge export tree (not present locally), merge into مجلس tree, Leader acceptance/I-00.
