# I-409 peer_pairing_guard (tools/qa/i409_peer_pairing_guard/)

Read-only stdlib guard for the peer-pairing contract. A file that
mentions peer pairing (English or Arabic) must carry a non-empty
`signed-identity-evidence:` marker (or an explicit signed-identity
statement) in the same file; otherwise it is rejected with
`PAIRING_WITHOUT_SIGNED_IDENTITY`, and if it also lacks an explicit
`NOT TESTED` it gets `MISSING_NOT_TESTED_FOR_UNSIGNED_PAIRING`.
Claiming pairing is secure/safe/trusted (or آمن) without a non-empty
`signature-decision-evidence:` marker is rejected with
`PAIRING_SECURE_CLAIM_BEFORE_SIGNATURE_DECISION` — pairing security
must not be claimed before DreamScape's signature decision. A literal
`pairing_secret/code/key/token` value is `PAIRING_SECRET_LITERAL`
(placeholders and `${...}` references are fine) and is never echoed.

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only.

Run: `python3 peer_pairing_guard.py <file>...`
Tests: `python3 -m unittest`
