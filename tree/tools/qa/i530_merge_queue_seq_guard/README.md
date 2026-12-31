# I-530 merge-queue seq freshness guard (R2)

Checks a merge-queue list for seq freshness against the current head.

- The list must visibly declare `حتى seq N` / `as of seq N`. Every
  visible declaration is checked; a negated one («ليست حتى seq N»,
  "not as of seq N") does not count, and conflicting declarations
  fail with AS_OF_CONFLICT (repeating the same value is fine).
- Every `I-<n>` entry must cite a `seq` after it on the same line.
- Declared/cited seqs must not exceed `--latest-seq` (future) and must
  not lag it by more than `--max-age` (default 500).
- Code fences (backtick or tilde, any length >= 3), indented code
  blocks, blockquotes, HTML comments (closed or unclosed) and inline
  code spans (any backtick run length) do not count.
- A malformed seq token glued to letters (`seq 23539abc`) is
  INVALID_SEQ, never silently truncated; Arabic punctuation glued to
  the number (`seq 23539،` / `seq 23539؛`) is fine.
- Arabic diacritics/tatweel are normalized before matching, so a
  negated «ليستْ/غيــر حتى seq N» still does not count and a real
  «حتّى/حتــى seq N» does; a real declaration after a negated one on
  the same line («ليست حتى seq 22000 بل حتى seq 23544») counts.
- Arabic-Indic digits and thousands separators are accepted.

Usage: `merge_queue_seq_guard.py QUEUE.md --latest-seq N [--max-age M]`
Exit 0 clean, 1 problems (MISSING_AS_OF, AS_OF_IN_FUTURE, AS_OF_STALE,
AS_OF_CONFLICT, INVALID_SEQ, ENTRY_MISSING_SEQ, ENTRY_SEQ_IN_FUTURE,
ENTRY_SEQ_STALE, NO_ENTRIES), 2 usage/input error.
Tests: `python3 -m unittest`.
