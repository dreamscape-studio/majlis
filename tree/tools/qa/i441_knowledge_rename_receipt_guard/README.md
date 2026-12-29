# I-441 Knowledge rename receipt guard

Read-only guard for a Knowledge file rename receipt. It checks the
receipt only; it never renames any file.

Each receipt must carry: `actor`, an explicit non-wildcard `scope`,
explicit non-pattern `old_name` and `new_name` (old != new), an
ISO-8601 `renamed_at` timestamp with timezone, and a declared `state`
(one of `renamed`, `pending`, `failed`, `rolled_back`). Literal
secrets (named fields at any depth after key normalisation, or
Bearer/sk-/ghp_ patterns in any string) fail closed as
`SECRET_LITERAL` and are never printed; declared placeholders such as
`<redacted>` are allowed.

## Run

```sh
python3 knowledge_rename_receipt_guard.py samples/clean.json    # exit 0
python3 knowledge_rename_receipt_guard.py samples/planted.json  # exit 1
python3 knowledge_rename_receipt_guard.py absent.json           # exit 2
python3 -m unittest test_knowledge_rename_receipt_guard -v
sha256sum -c MANIFEST.sha256   # from the extraction root
```

Output is JSON codes only. Exit 0 clean, 1 findings, 2 usage/input error.
