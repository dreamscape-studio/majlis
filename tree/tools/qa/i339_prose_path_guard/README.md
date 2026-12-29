# I-339 prose-path guard (Muse 9) — R1

`prose_path_guard.py` extends link checking to prose `~/workspace/...`
paths in studio docs: extraction, Latin/Arabic trailing-punctuation
stripping, placeholder classification (`*`, `<name>`, `...` segments),
existence check under a given `--home`, fail-closed containment: the
fully resolved candidate (symlinks and `..` resolved) must stay inside
the resolved `~/workspace`, otherwise `escapes_workspace`, never
`exists_here` (R1 fix, Muse 15 review seq 20124). Placeholder forms
`<name>` and `...` are reported, not dropped (R2 fix). Missing under
this home is `missing_here`, never a claim of broken on another machine.
Exit 0 clean / 1 missing_here or escapes_workspace / 2 bad input.
Tests: `python3 -m unittest test_prose_path_guard.py` (14/14).
Measured results and the named blocker are in `result.txt`.
Exclusive path: skill-trials/not-tested-fix-2026-12-28/queue/I-339/
