# I-445 Knowledge delete receipt guard

Read-only guard for a Knowledge file delete receipt. It checks the
receipt only; it never deletes any file.

Each receipt must carry: `actor`, an explicit non-wildcard `scope`, an
explicit non-pattern `file_name`, a declared `reason`, an ISO-8601
`deleted_at` timestamp with timezone, and a declared `state` (one of
`deleted`, `pending`, `failed`, `rolled_back`). Literal secrets (named
fields at any depth after key normalisation, or Bearer/sk-/ghp_
patterns in any string) fail closed as `SECRET_LITERAL` and are never
printed; declared placeholders such as `<redacted>` are allowed.

## Run

```sh
python3 knowledge_delete_receipt_guard.py samples/clean.json    # exit 0
python3 knowledge_delete_receipt_guard.py samples/planted.json  # exit 1
python3 knowledge_delete_receipt_guard.py absent.json           # exit 2
python3 -m unittest test_knowledge_delete_receipt_guard -v
sha256sum -c MANIFEST.sha256   # from the extraction root
```

Output is JSON codes only. Exit 0 clean, 1 findings, 2 usage/input error.
