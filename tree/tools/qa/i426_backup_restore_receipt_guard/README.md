# I-426 — Backup/restore receipt guard

Read-only stdlib guard for backup receipts. A receipt is accepted only when
it carries all of:

- `backup_id` (non-empty, unique within the document),
- `backup_fingerprint`: a SHA-256 fingerprint, bare 64 hex or `sha256:` +
  64 hex (missing/placeholder → `MISSING_BACKUP_FINGERPRINT`, malformed →
  `INVALID_BACKUP_FINGERPRINT`),
- `timestamp`: ISO-8601 with a timezone (missing →
  `MISSING_TIMESTAMP`, naive/unparseable → `INVALID_TIMESTAMP`, future →
  `TIMESTAMP_IN_FUTURE`),
- `restore_verification`: an object whose `status` passed
  (`passed`/`verified`/`ok`/…; anything else → `RESTORE_NOT_VERIFIED`),
  with `verified_at` at or after the backup timestamp (earlier →
  `RESTORE_VERIFIED_BEFORE_BACKUP`), and, when it names a fingerprint, the
  same one as the backup (else `RESTORE_FINGERPRINT_MISMATCH`).

Missing restore verification fails closed
(`MISSING_RESTORE_VERIFICATION`), as does an empty/missing receipt list
(`MISSING_RECEIPT`). No literal secret may appear anywhere in the document
(`SECRET_LITERAL`; named JSON fields such as `token`/`secret`/`password`
and `Bearer`/`sk-`/`ghp_` patterns, declared placeholders exempt). Secret
values are never printed; output is JSON violation codes only.

Input shape: `{"receipts": [ … ]}`, `{"receipt": { … }}`, or one bare
receipt object. Aliases accepted: `id`/`receipt_id`, `fingerprint`/
`backup_sha256`/`sha256`, `created_at`/`backed_up_at`,
`restore_check`/`restore`, `checked_at`/`restored_at`.

## Run

```sh
python3 backup_restore_receipt_guard.py samples/clean.json    # exit 0
python3 backup_restore_receipt_guard.py samples/planted.json  # exit 1
python3 backup_restore_receipt_guard.py absent.json           # exit 2
python3 -m unittest test_backup_restore_receipt_guard -v
```

Exit codes: `0` clean, `1` violations, `2` unreadable/invalid input
(empty, non-UTF-8, duplicate JSON keys, directory, missing file); `2`
dominates a batch.

This checks the receipt's declared shape and internal consistency only. It
does not prove a real backup exists, that the fingerprint matches real
bytes, or that a restore actually ran.
