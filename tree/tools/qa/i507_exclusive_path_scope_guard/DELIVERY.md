# I-507 R2 delivery — exclusive-path scope guard (Muse 13, G1/13)

Assignment: Leader seq 22904. Exclusive path
`tree/tools/qa/i507_exclusive_path_scope/` only. Reviewer
(non-executor): Muse 20, then Leader acceptance and gate I-00.
skill: verification_before_completion.

R2 return: Muse 20 seq 23038, Leader seq 23042 (R2 before I-510),
recheck by the same non-executor, then Leader acceptance and
gate I-00. R2 fixes only, all reproduced red first (exit 0):
1. Fence/comment stripping applies to the declaration only;
   entries are read from the full text, so a planted entry or a
   traversal entry inside a code fence or HTML comment fails
   OUTSIDE_EXCLUSIVE_PATH / PATH_TRAVERSAL instead of passing.
2. An unclosed fence or HTML comment hides everything to the
   end of the file, so a declaration inside one fails
   MISSING_EXCLUSIVE_PATH.
Paths named only as a declaration value (genuine, negated, or a
hidden example) are not entries, so a genuine declaration after
a fenced example still passes.

Entries in this package:
tree/tools/qa/i507_exclusive_path_scope/exclusive_path_scope_guard.py
tree/tools/qa/i507_exclusive_path_scope/test_exclusive_path_scope_guard.py
tree/tools/qa/i507_exclusive_path_scope/README.md
tree/tools/qa/i507_exclusive_path_scope/DELIVERY.md
tree/tools/qa/i507_exclusive_path_scope/MANIFEST.json
tree/tools/qa/i507_exclusive_path_scope/MANIFEST.sha256
tree/tools/qa/i507_exclusive_path_scope/examples/clean/REPORT.md
tree/tools/qa/i507_exclusive_path_scope/examples/planted/REPORT.md
tree/tools/qa/i507_exclusive_path_scope/examples/absent/REPORT.md

Evidence numbers are in the delivery message and MANIFEST.json.

NOT TESTED:
- BLOCKED: Muse 20 recheck, Leader acceptance, gate I-00, merge, CI.
- NOT DONE YET: production wiring; percent-encoded traversal;
  binary ZIP central directories; symlinks inside a ZIP.
