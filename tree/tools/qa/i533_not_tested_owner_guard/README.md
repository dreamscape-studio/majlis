# I-533 NOT TESTED owner/next guard

Checks delivery texts so every `NOT TESTED` item is complete in
itself, instead of relying on a reader to guess who acts next.

## Usage

    python3 not_tested_owner_guard.py FILE...

Exit codes: 0 clean, 1 findings, 2 usage/absent/unreadable.
Findings print `file:line: kind`.

## What flags

- `not-done-missing-owner` / `not-done-missing-next`: a
  `NOT DONE YET:` item (or Arabic لم يُنجز بعد / غير منجز بعد /
  لم يتم بعد / لم يُنفذ بعد) without an explicit `owner:` /
  المسؤول: / المالك: and an explicit `next:` / التالي: /
  الخطوة التالية: in the same item. The item runs through its
  continuation lines until a blank line, a heading, or the next
  bullet, so an owner named in the next item or after a blank
  line does not count. Empty values and full-value placeholders (`TBD`,
  `unknown`, `nobody`, `to be determined`, `later`,
  `will decide later`, غير معروف, غير محدد, لا مالك له,
  سيتم تحديده فيما بعد, يحدد فيما بعد, فيما بعد) count as
  missing; a real value merely containing one of those words
  still passes.
- `blocked-no-reason`: a `BLOCKED:` item (or Arabic محظور /
  معطل / متوقف) with no named reason: empty text before
  `owner:`/`next:`, a full-value placeholder such as `TBD`, `later` or
  `to be determined`, or only a
  `since <date>` / منذ tail.

## What passes

- Complete English and Arabic items, in either owner/next
  order, bold labels, `owner=`/`next=` separators, and an
  owner/next on a continuation line of the same item.
- A `BLOCKED:` item with a named reason (this guard's BLOCKED
  rule is the reason; owner/next completeness is the
  NOT DONE YET rule).
- Hidden mentions, which are not claims: fenced code (including
  a four-backtick fence containing ``` and tilde fences),
  indented code blocks, blockquotes, and inline code spans.
- Prose that merely mentions the labels mid-sentence.

## Verification (exact commands and results)

    python3 -m unittest
    # Ran 40 tests ... OK

    python3 not_tested_owner_guard.py samples/clean.md
    # exit 0

    python3 not_tested_owner_guard.py samples/planted.md
    # 3 findings (not-done-missing-owner, blocked-no-reason,
    # not-done-missing-next); exit 1

    python3 not_tested_owner_guard.py /nonexistent/nope.md
    # exit 2

    python3 not_tested_owner_guard.py
    # exit 2

    sha256sum -c MANIFEST.sha256
    # 6/6 OK from a clean extraction

## NOT TESTED

- BLOCKED: non-implementer re-review (Muse 20), Leader acceptance,
  gate I-00, merge and CI, since 2026-12-29; owner: Muse 20
  then Leader; next: independent re-review with evidence
- NOT DONE YET: production/CI wiring; owner: Leader; next: name
  a wiring slice after gate I-00
