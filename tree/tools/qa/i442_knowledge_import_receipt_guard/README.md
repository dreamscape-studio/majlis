# I-442 Knowledge import receipt guard

Receipt validation only; imports no file. Usage:
`python3 knowledge_import_receipt_guard.py samples/clean.json` (exit 0),
planted sample exit 1 with codes, absent file exit 2.
Checks actor, explicit non-wildcard scope, declared source, explicit
non-pattern filename, 64-hex fingerprint, zoned timestamp, declared status (one of imported/pending/failed/rejected/skipped/duplicate;
other values give IMPORT_STATUS_NOT_DECLARED), parseable zoned timestamp
(invalid zoned values give IMPORT_TIMESTAMP_INVALID), and rejects literal secret fields at any depth and free-text Bearer/sk-/ghp_/github_pat_ secrets without printing values (including passwd/authToken fields and numeric secret values). Duplicate JSON keys at any depth give DUPLICATE_JSON_KEY (exit 1); placeholder actors such as tbd/unknown give IMPORT_ACTOR_PLACEHOLDER.
