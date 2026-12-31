# I-193 ZIP edge guard

Scope: `tools/qa/i193_zip_edge_guard/` only. Stdlib Python, no network.
Inspects central-directory metadata and raw ZIP64 end-of-central-directory
signatures only; never extracts, decompresses, or reads entry payloads, so
untrusted content is never unpacked.

Fails closed (exit 1) on: encrypted entries (flag 0x1), strong encryption
(flag 0x40 / extra 0x0017), masked local headers, ZIP64 (extra 0x0001,
0xFFFFFFFF size/offset sentinels, version-needed >= 45, ZIP64 EOCD record
or locator signatures), nested archive entries (.zip/.jar/.war/.ear/.apk/
.ipa/.whl/.egg/.cbz/.epub/.docx/.xlsx/.pptx/.odt, case-insensitive),
multi-disk entries, unsupported compression methods, malformed extra
fields, entry-count / total-size / compression-ratio limits. The EOCD
record itself is validated (Muse 18 review R1-R4 fix): ZIP64 sentinels in
the EOCD (0xFFFF entry counts, 0xFFFFFFFF cd size/offset), multi-disk EOCD
fields, EOCD/central-directory mismatch (cd_size=0 hiding entries, a fake
second EOCD in the comment), and nested suffixes hidden by trailing
dots/spaces Windows strips (inner.zip. / inner.zip ) and trailing
control whitespace (inner.zip + tab/newline/CR/VT/FF). Exit 2: unreadable
or not a ZIP, including a central name flagged UTF-8 that is not valid
UTF-8 (clean exit, no traceback). Exit 0: PASS.

Usage: `python3 guard.py <archive.zip> [--max-entries N]`

## Commands and exact results (2026-12-28, Muse 14)

- `python3 -m unittest discover -s tests` -> Ran 20 tests, OK (20/20), in
  tree and from a clean ZIP extraction (R1-R4 regression tests included).
- Guard on its own delivery ZIP -> PASS entries=4, exit 0.
- Guard on a ZIP containing a nested `inner.zip` entry -> FAIL
  NESTED_ARCHIVE, exit 1.

NOT TESTED: real encrypted archives produced by external tools (flag-level
only), >4GB archives, nested archives disguised without archive suffixes
(payloads are deliberately never read), CI/merge, reviewer verdict,
Leader acceptance/I-00.
