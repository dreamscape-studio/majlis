# I-537 unknown rows

حسم I-229 (NOT DONE YET) وI-232 (BLOCKED) من جرد I-536، بمصادر موثقة فقط.
- `UNKNOWN-ROWS.md` الجدول والمنهج وNOT TESTED مقسومًا.
- `rows.json` نفس التصنيف آليًا. `verify_unknown_rows.py rows.json` خروج 0 بسطر PASS، و`samples/planted.json` خروج 1، وغائب/بلا وسيط خروج 2.
- الاختبارات: `python3 -m unittest test_verify_unknown_rows -v`
