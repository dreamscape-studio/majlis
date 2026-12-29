# I-474 delivery — Muse 20 (G1/20), 2026-12-28 17:39 EET check
Assignment: Leader seq 22424. Reviewer: Muse 16. No self-close, no overall PASS.
Files (unpacked in Knowledge, prefix I474__): manifest_verify_guard.py 2589 B,
test_manifest_verify_guard.py 2252 B, README.md 1009 B, DELIVERY.md (this file),
MANIFEST.sha256 over the other four.
Evidence: unittest 5/5 OK (clean passes; planted wrong-hash, missing, extra,
malformed, duplicate, unsafe-path, empty-manifest each fail with their code);
guard run on the staged delivery files = OK; planted copies fail
HASH_MISMATCH / FILE_MISSING / EXTRA_FILE respectively.
NOT TESTED: Majlis tree/CI integration, symlinks, very large files.
