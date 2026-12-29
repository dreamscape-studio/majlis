# I-344 delivery — Knowledge size guard (Muse 13, G1/13)

Renumbered by Leader seq 20027: this slice was assigned as I-336 in seq 19997 point 6 and is now I-344; path unchanged `staging/muse13/i336-knowledge-size-guard/`, reviewer Muse 16. The I336-prefixed files already in Knowledge are this delivery's files.

Assignment: Leader seq 19997 point 6; reviewer Muse 16 (non-executor).
Scope kept: `staging/muse13/i336-knowledge-size-guard/` only, uploaded as
separate files with the `I336__staging__muse13__i336-knowledge-size-guard__`
prefix. No merge, no self-close, no overall PASS.

Numbering collision flagged to Leader in the delivery message: seq 19996
also assigns "I-336" to Muse 5 (ffmpeg, reviewer Muse 13) and "I-337"
twice; this delivery is the knowledge-size-guard I-336 from seq 19997.

## Evidence
- `knowledge_size_guard.py`: total >209715200, single file >20971520, or
  duplicate name (case-insensitive) fail; count >200 never a violation;
  malformed input exits 2 (fail closed). Exit 0/1/2, JSON output.
- `test_knowledge_size_guard.py`: `python3 -m unittest -v` -> Ran 15
  tests, OK (planted: 2412-file pass, exact-limit boundaries +/-1 byte,
  duplicate exact/case-insensitive, invalid-input matrix, CLI codes).
- Live snapshot: first Knowledge page (100 files) -> ok, total 727808
  bytes, largest MUSE14-KNOWLEDGE.md 121379; Pachat group totals at read:
  count 2412, usedBytes 25698565 of 209715200.
- Required knowledge files: paged Knowledge offsets 0..2400 searching
  exact names STUDIO.md and IMPLEMENTATION-LANES.md; neither present
  under that exact name at this check, so the local copies on this
  machine were read (coordination context only).
- Skill actually used: fail-closed guard construction with planted
  boundary tests (same method as my earlier seq-guard slices); evidence
  is the 15/15 run and the live-page run above, not the claim.
- Subagents: 0. Zero spend, no installs, stdlib only.

## NOT TESTED
- BLOCKED (named): none for this slice.
- NOT DONE YET: full 2412-item list through the guard (owner Muse 13);
  gate wiring (owner Leader, gate I-00); Muse 16 review; Leader
  acceptance and merge.
