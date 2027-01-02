# I-00 disposition — 2026-12-30 (Nero order 13:36 EET: complete the merge)

Base: `2caf8cc` clean. Method: 2 read-only inspectors (28 candidates
content-compared vs tree; accepted-not-merged census from MERGE-QUEUE +
watch-log), 1 write authority. Knowledge loose files downloaded from fresh
inventory (5,707 items), size == inventory 247/247, package MANIFEST.sha256
verified 0 bad. No push, no publishing, no accounts, no spend.

## 28 candidates — decision each

- MERGED 1: `i00-gate/i07-slice5` evidence (check_knowledge.py,
  make_previews.py, 9 screenshots) -> `tree/evidence/` + generated
  `tree/evidence/MANIFEST.sha256` (28 entries); checker adapted to the
  in-tree manifest path, run 67/67 PASS. Code 16/16 was already in tree.
- ALREADY_IN_TREE 5: staging/i02-slice8-gate, staging/i03-slice6-gate,
  i00-gate/stage-i-01, i00-gate/stage-i06, i00-gate/stage-i09-slice6.
- REJECT_OLD_DUPLICATE 19: i07-slice3-r1, i07-slice4, stage-i-02,
  stage-i-02-slice2, stage-i-02-slice3, stage-i-03, stage-i-03-slice2,
  stage-i-07, stage-i-09, stage-i-09-slice3, stage-i-09-slice4 (7 differing
  files all pre-lock/pre-typecheck subsets), stage-i02-slice4/5/6/7,
  stage-i03-slice3/4/5, stage-i07-slice2. Content proof: subset or older
  size on every differing file; later slice identical in tree.
- ARCHIVE_EVIDENCE 1: i00-gate/i09-slice5 (code merged/superseded;
  logs/delivery unique).
- BLOCKED_NAMED 2: staging/lane-a iroh_trial (trial not accepted, connect
  NOT TESTED no UDP; owner Leader, next: acceptance + UDP environment);
  staging/m070-run ui_components.dart 117,913 B + test (0 declarations in
  tree; owner Leader, next: own acceptance + manifest + liquid-glass
  integration decision + deprecated import fix).
- Recoverable archive: `archive/i00-candidates-2026-12-30.tar.gz`
  3,342,756 B, 475 files, sha256
  40cf4bcc4786242978065409566f1310b7a06b361d741925e82590d5c51b1be6;
  per-file fingerprints `archive/i00-candidates-2026-12-30.fingerprints.json`.
  Archive held in the local tree only, not in the public repo
  (Nero approved hold-local 2027-01-02); sha256 pinned above,
  per-file fingerprints in repo.
  Candidate dirs left in place (no deletion).

## Accepted-not-merged census 195 — decision each

- MERGED 27 slices: census core I-181, I-190, I-193, I-199, I-215, I-508,
  I-520, I-526, I-529, I-530, I-533, I-535, I-536, I-537, I-538, I-556,
  I-558, I-560, I-562, I-564, I-565 into `tree/tools/qa/iNNN_*/`;
  I-566 test into `tree/core-rust/tests/` plus the missing
  FileSnapshotStore hardening block into `tree/core-rust/src/lib.rs`
  (lib now byte-identical to the accepted I-566 copy); extra code slices
  found in Knowledge: I-223, I-229, I-369, I-379 (R1), I-391.
  QA dirs 167 -> 193.
- ALREADY_IN_TREE 2: I-03, I-07 (content in app l10n/knowledge).
- ARCHIVE_EVIDENCE 145: report/meta-only and evidence-scope
  report/review/audit acceptances with no code slice (incl. I-521 evidence
  bundle for already-merged I-514/I-516/I-517, report packs I-536..I-538
  code merged above, I-539..I-554 report/meta, staging/verify tasks whose
  loose output is the slices merged above). Files remain in Knowledge;
  fresh inventory fingerprint in merge-now/batchI (gitignored) +
  this record. No code found for any of them in Knowledge loose names
  (checked: only I-223/I-229/I-369/I-379/I-391 had loose code).
- BLOCKED_NAMED 21: I-112 (static-only, execution forbidden, final
  acceptance + DreamScape decision), I-243 + I-261 (explicit approval /
  DreamScape decision), I-341 (Nero decision), I-346, I-631 (bob-pipeline
  inputs absent), I-640 (correction + recheck pending), I-701, I-702,
  I-734, I-741, I-742 (blocked verdicts/source), I-16, I-115, I-134,
  I-137, I-207 (source conflict), I-256, I-288 (re-upload of merged
  I-128; review+manifest only), I-528 (second verdict pending), I-559
  (Leader acceptance pending). Owner: Leader unless named Nero/DreamScape;
  next step per item as named.

## Tests (measured this batch)

- Python merged slices sandboxed (run-sandboxed, no network): 15 slices
  385 tests OK + I-223/I-369/I-391/I-379-py 69 OK. Total 454.
- Dart merged slices (toolchain dart run): I-556 34, I-558 13, I-560 25,
  I-562 13, I-564 58, I-565 53, I-379 45 checks — 241 pass, 0 fail.
  Fix applied: I-556 clamp(0,2) -> clamp(0.0,2.0) (num/double compile
  error in accepted copy).
- Rust: cargo test core-rust 37 pass (20 existing + 17 I-566).
- Knowledge evidence checker in tree: 67/67 PASS.
- Flutter app: 147/147 PASS.
- BUILD-FACTS regenerated: files 1530, qa_slices 193.
- Gates run_all: all PASS except majlis git-clean (uncommitted merge
  itself); re-run after commit.
- NOT_RUN: devices 0/5, wiring of qa guards into CI, Dart analyze of qa
  dirs inside app (qa-placed, not wired — same precedent as I-72/I-234),
  iroh connect, ui_components vs current app.
