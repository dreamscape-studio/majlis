# I-419 invite_link_expiry_guard (tools/qa/i419_invite_link_expiry_guard/)

Read-only stdlib guard for the invite-link expiry contract.
A file on the topic (English or Arabic) is rejected when it claims an
expired or used invite link is accepted/allowed/valid
(`EXPIRED_OR_USED_INVITE_ACCEPTED`), when it allows the link to be
reused (`INVITE_REUSE_ALLOWED`), when it states no explicit expiry
duration (`MISSING_INVITE_EXPIRY`; state it with a non-empty
`invite-link-expiry:` marker), when it states no explicit single-use
limit (`MISSING_INVITE_SINGLE_USE`; state it with
`invite-max-uses: 1`), or when it carries a literal
`invite_secret/token/code/key` value (`INVITE_SECRET_LITERAL`, never
echoed; placeholders and `${...}` are fine).

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only.

Run: `python3 invite_link_expiry_guard.py <file>...`
Tests: `python3 -m unittest`
