# I-349 Knowledge inventory guard

`knowledge_inventory.py` reads a manifest JSON and reports, as JSON:
duplicate names, files over the per-file limit (default 20 MiB), and the
total against the total limit (default 200 MiB) with remaining bytes.

Accepted manifest shapes: a list of items, or an object with `items`/`files`
(optionally nested under `knowledge`); each item is
`{"name": str, "bytes"|"size": int}`. Anything else fails closed.

## Usage

```
python3 knowledge_inventory.py manifest.json
python3 knowledge_inventory.py manifest.json --per-file-mib 20 --total-mib 200
```

Exit codes: 0 clean, 1 violations (duplicate_names / oversize_files /
total_over_limit), 2 bad input.

## Tests

```
python3 -m unittest -v test_knowledge_inventory
```

Planted fixtures cover clean inventory, duplicates, the exact 20 MiB
boundary, total over limit, manifest shapes, fail-closed bad items, and
CLI exit codes 0/1/2 with custom limits. Python 3 stdlib only.
