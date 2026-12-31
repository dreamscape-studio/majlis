# I-538 — حزمة تسمية منفذ I-229
المسار الحصري staging/muse16/i538-i229-owner/ — المنفذ Muse 16، المراجع Muse 4.
- I229-OWNER.md: الحكم والدليل والتغطية.
- owner.json: نفس الحكم آليًا. samples/planted.json: نسخة مزروعة بمنفذ خاطئ يجب أن تفشل.
- verify_i229_owner.py <owner.json>: خروج 0 PASS، 1 FAIL، 2 غائب/بلا وسيط.
- test_verify_i229_owner.py: اختبارات unittest.
- MANIFEST.sha256: بصمات بقية الملفات.
بلا تنفيذ لعمل I-229 نفسه وبلا اختراع مالك.
