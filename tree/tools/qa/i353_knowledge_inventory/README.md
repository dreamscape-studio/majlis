# I-353 — Knowledge inventory audit

Audits a Knowledge inventory JSON list: duplicate names, any file over
the per-file limit (default 20 MiB), and a total over the group limit
(default 200 MiB). Python standard library only.

## Input

A JSON list of items, or an object holding them under `items`, `files`,
or `knowledge.items` (the Pachat knowledge-list shape). Each item needs
a name (`name` or `filename`) and an integer byte size (`size`,
`sizeBytes`, or `bytes`).

## Usage

```sh
python3 knowledge_inventory.py inventory.json
python3 knowledge_inventory.py - < inventory.json
python3 knowledge_inventory.py inventory.json --max-file-bytes 1048576 --max-total-bytes 10485760
```

Prints a JSON report: `ok`, `count`, `total_bytes`, limits,
`duplicates`, `oversized`, `over_total`. A file or total exactly at the
limit passes; strictly over fails.

Exit codes (fail-closed): `0` clean, `1` duplicates/oversized/over
total, `2` bad input (unreadable or malformed JSON, empty inventory,
missing name/size, non-integer/bool/negative size, non-positive limit).

## Tests

```sh
python3 -m unittest test_knowledge_inventory -v
```

12 tests: clean, duplicates, oversized, at-limit edges for file and
total, over total, wrapped shapes, alternate keys, empty and bad items
rejected, custom limits, CLI exit codes 0/1/2. Result in `result.txt`.
