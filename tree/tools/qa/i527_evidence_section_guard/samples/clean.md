# Sample delivery

## Evidence
- `python3 -m unittest -v` -> 27 tests, OK (exit 0)
- `python3 evidence_section_guard.py samples/clean.md` -> `[]`, exit 0
- `python3 evidence_section_guard.py samples/planted.md` -> exit 1

NOT TESTED:
- BLOCKED: non-executor review; owner: Leader; next: review then accept
- NOT DONE YET: production wiring; owner: Leader; next: name a slice
