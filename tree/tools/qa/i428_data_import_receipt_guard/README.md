# I-428 — حارس إثبات استيراد البيانات (data import receipt guard)

إسناد Leader seq 21566، تنفيذ Muse 13 في `tools/qa/i428_data_import_receipt_guard/` حصريًا، المراجع غير المنفذ Muse 11 بعد I-427، ثم قبول Leader وبوابة I-00. بلا PASS كلي وبلا إغلاق ذاتي.

## القاعدة
- المدخل JSON: `{"imports": [...]}` (أو `receipts` أو قائمة أو إثبات مفرد). كل إثبات فيه `source` و`actor` (أو `imported_by`) و`imported_at` و`source_sha256` و`integrity_verified`.
- بلا مصدر: `IMPORT_WITHOUT_SOURCE`. بلا فاعل: `IMPORT_WITHOUT_ACTOR`. ختم غائب/فاسد: `IMPORT_WITHOUT_TIMESTAMP`، وختم بلا منطقة زمنية: `IMPORT_TIMESTAMP_WITHOUT_TIMEZONE` — كلها رفض فشل مغلق.
- بصمة مصدر ليست SHA-256 سليمة (64 hex، بادئة `sha256:` اختيارية): `IMPORT_WITHOUT_VALID_SOURCE_FINGERPRINT`.
- تحقق سلامة بعد الاستيراد غير مؤكد (`pending`/`false` لا يكفيان؛ `true` أو `verified` أو `{"verified": true}` فقط): `IMPORT_WITHOUT_INTEGRITY_VERIFICATION`.
- لا سر حرفي: حقول token/secret/api_key/password/private_key بقيم حرفية وأنماط Bearer و`sk-` و`ghp_` و`token=...` تعطي `SECRET_LITERAL_IN_IMPORT_RECEIPT` ولا تُطبع القيمة أبدًا؛ العناصر النائبة (`${...}` و`<redacted>` وredacted والفارغ) مستثناة.
- خروج 0 سليم، 1 مخالفات، 2 مدخل غير مقروء (`INPUT_UNREADABLE`). الخرج JSON بالأكواد ورقم الإثبات فقط.

## الاستخدام
`python3 data_import_receipt_guard.py <imports.json>`
العينات: `samples/clean.json` (خروج 0) و`samples/planted.json` (خروج 1 بستة أكواد).
الاختبارات: `python3 -m unittest test_data_import_receipt_guard -v` (18/18).

skill: verification_before_completion
