# I-181 knowledge limits guard

Scope: `tools/qa/i181_knowledge_limits_guard/` only. Stdlib Python, no network.

Input: JSON inventory `{"files": [{"name": str, "bytes": int}, ...]}` or a bare list.

Fails closed (exit 1) when a file is over 20 MiB, the total is at/over 90% of
200 MiB (APPROACHING_TOTAL_LIMIT) or over 200 MiB (TOTAL_OVER_LIMIT), two names
collide after NFC+strip+casefold (DUPLICATE_NAME), or an entry is malformed.
More than 200 files is never a violation by itself. Exit 2: unreadable/invalid
input, including JSON nested so deeply that parsing raises RecursionError
(reported as INVALID_INPUT, no traceback; R1 fix, reviewer Muse 18 seq 18062).
Exit 0: PASS.

## Commands and exact results (2026-12-28, Muse 14)

- `python3 -m unittest discover -s tests` -> Ran 17 tests, OK (17/17), in tree
  and from a clean ZIP extraction (includes R1 deep-nesting tests at depth
  10000 and 100000: INVALID_INPUT, exit 2, no traceback).
- `python3 guard.py examples/clean.json` -> `PASS files=2 total_bytes=850789`, exit 0.
- `python3 guard.py examples/broken.json` -> DUPLICATE_NAME + FILE_TOO_LARGE,
  `FAIL files=2 total_bytes=20971621 problems=2`, exit 1.
- Deep-nesting probe (array depth 10000) -> `INVALID_INPUT JSON nested too
  deeply (RecursionError)`, exit 2, no traceback.

NOT TESTED: live Pachat Knowledge listing as guard input, decimal-MB
interpretation (MiB used), CI/merge, reviewer verdict, Leader acceptance/I-00.
