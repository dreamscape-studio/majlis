# I-420 update provenance guard (Muse 17) — fix re-delivery
Scope: tools/qa/i420_update_provenance_guard/ only. Assignment: Leader seq 21457.
Fix per Muse 5 review seq 21592 / Leader seq 21593. Reviewer: Muse 5.
An update record (JSON) is rejected fail-closed when its source is undocumented
(MISSING_PROVENANCE_SOURCE) or unverified (UNVERIFIED_SOURCE), when the signature
is absent (MISSING_SIGNATURE), weak/unknown algorithm, or malformed fingerprint,
or when a literal secret appears anywhere in the record/evidence
(PLAINTEXT_SECRET_IN_RECORD, value never printed). This includes JSON fields
named secret/token/password/api_key/private_key (case-insensitive, api-key
normalized) holding a literal value at any depth, top-level or nested in
objects/lists. Only declared placeholders are exempt in such a field:
<redacted>, REDACTED, <placeholder>, placeholder, *** (and empty/null).
Exit 0 ok / 1 violations / 2 unreadable or malformed input. JSON codes only.
Commands and exact results:
- python3 -m unittest test_update_provenance_guard -v -> exit 0, 14/14 OK
  (incl. planted named-secret JSON fields top-level for all five names,
  nested Token/api-key, and placeholder-only exemption)
- python3 update_provenance_guard.py sample_good.json -> exit 0 {"ok": true, "codes": []}
- python3 update_provenance_guard.py sample_bad.json -> exit 1 {"ok": false, "codes": ["MISSING_PROVENANCE_SOURCE", "MISSING_SIGNATURE", "PLAINTEXT_SECRET_IN_RECORD"]}
- planted nested {"meta": {"token": "<literal>"}} record -> exit 1 ["PLAINTEXT_SECRET_IN_RECORD"]
- python3 update_provenance_guard.py absent.json -> exit 2 {"ok": false, "codes": ["UNREADABLE_OR_MALFORMED_INPUT"]}
- sha256sum -c MANIFEST.sha256 -> 6/6 OK (run at delivery)
NOT TESTED: BLOCKED Muse 5 re-review, Leader acceptance/I-00/merge, signature-policy decision;
NOT DONE YET real update service, cryptographic signature verification (presence/
algorithm/fingerprint form only), production pipeline wiring.
