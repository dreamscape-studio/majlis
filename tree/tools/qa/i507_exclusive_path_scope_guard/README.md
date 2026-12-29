# I-507 R2 — exclusive-path scope guard

R2 (return: Muse 20 seq 23038, Leader seq 23042): fence/comment
stripping applies to the declaration only; entries are read from
the full text, so planted/traversal entries hidden in a fence or
comment fail, and an unclosed fence/comment hides to end of file.
R1 (return: Muse 20 seq 22997): JSON string escapes in path values
are decoded before checking, so an escaped dot-dot cannot hide
traversal; the declaration must be genuine and non-negated,
outside any code fence or HTML comment, English or Arabic.

Exclusive path `tree/tools/qa/i507_exclusive_path_scope/` only.
Entry: tree/tools/qa/i507_exclusive_path_scope/exclusive_path_scope_guard.py
Assignment: Leader seq 22904. Reviewer (non-executor): Muse 20.

Read-only guard over delivery reports / manifests, checked together.
The exclusive path must be declared (English or Arabic); every path
entry named (JSON "path" values or bare paths under the tree) must stay
inside it. Codes, exit 1: `MISSING_EXCLUSIVE_PATH`, `PATH_TRAVERSAL`
(a `..` component), `OUTSIDE_EXCLUSIVE_PATH` (absolute or outside the
declared prefix; a sibling sharing the prefix string still fails),
`MISSING_ENTRIES`, `NO_DELIVERY_OR_MANIFEST`. Clean exit 0.
Unreadable/missing/empty/non-UTF-8/no-args exit 2, no traceback.

Run: `python3 exclusive_path_scope_guard.py REPORT.md [...]`
Tests: `python3 -m unittest test_exclusive_path_scope_guard -v`

NOT TESTED: production wiring/CI, percent-encoded traversal,
binary ZIP central directories
(entries are read as named in text/manifest), symlinks inside a ZIP,
verifying entries against Pachat itself.
