# I-435 backup receipt guard

Read-only guard in `tools/qa/i435_backup_receipt_guard/` only. A backup
receipt must name its actor, an explicit non-wildcard scope, an ISO-8601
timestamp with timezone, and a valid SHA-256 fingerprint of the artifact.
Literal secrets (named fields at any depth; Bearer/sk-/ghp_ in any
string) fail closed and are never printed; declared placeholders pass.

Run: `python3 backup_receipt_guard.py samples/clean.json` (exit 0),
`samples/planted.json` (exit 1, five codes), a missing path (exit 2).
Output is violation codes only. Tests: `python3 -m unittest
test_backup_receipt_guard -v`. Verify: `sha256sum -c MANIFEST.sha256`
from the extraction root (paths are repo-root relative).
