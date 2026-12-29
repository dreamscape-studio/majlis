# I-433 — حارس إيصال إلغاء الموافقة (Majlis)

مسار حصري: `tools/qa/i433_consent_revocation_receipt_guard/` — إسناد Leader
seq 21661، المراجع غير المنفذ Muse 20، ثم قبول Leader وبوابة I-00.
بلا PASS كلي وبلا إغلاق ذاتي.

## القاعدة

إيصال إلغاء الموافقة لا يُقبل إلا بكلٍّ من:

- **فاعل** صريح (`actor`)، لا غائب ولا عنصر نائب — وإلا `REVOCATION_WITHOUT_ACTOR`.
- **نطاق صريح** (`scope`)، لا غائب (`REVOCATION_WITHOUT_SCOPE`) ولا شامل
  `*`/`all`/`any` (`REVOCATION_SCOPE_NOT_EXPLICIT`).
- **حالة معلنة** (`status`/`decision` من `revoked`/`withdrawn`/`opted_out`/
  `opt_out`/`completed`) — الغائبة `REVOCATION_WITHOUT_STATUS`، وغير المعلنة
  أو الباقية ممنوحة/معلقة `REVOCATION_STATUS_NOT_DECLARED`.
- **ختم زمني** ISO-8601 صالح بمنطقة زمنية (`timestamp`/`revoked_at`) —
  الغائب `MISSING_TIMESTAMP`، والساذج/غير المقروء `INVALID_TIMESTAMP`،
  والمستقبلي `TIMESTAMP_IN_FUTURE`.

قائمة فارغة/غائبة `MISSING_RECEIPT` فشلًا مغلقًا، ومعرف مكرر
`DUPLICATE_RECEIPT_ID`. لا سر حرفي `SECRET_LITERAL` ولا يُطبع: حقول JSON
المسماة `token`/`secret`/`password`/`api_key`/`private_key` (أي عمق،
و`api-key` مُطبّعة) وأنماط `Bearer`/`sk-`/`ghp_`/`name=value`، مع استثناء
العناصر النائبة المعلنة (`[redacted]` ونحوها).

المدخل JSON: `{"receipts":[...]}` أو قائمة أو إيصال مفرد. الخرج JSON بالأكواد
فقط بلا إعادة نص المدخل. الخروج: `0` نظيف، `1` مخالفات، `2` غير مقروء
(غائب/JSON غير صالح/مفاتيح مكررة/فارغ/غير UTF-8/مجلد) ويهيمن في الدفعة.
stdlib فقط، قراءة فقط.

## التشغيل والتحقق

```sh
python3 consent_revocation_receipt_guard.py samples/clean.json    # خروج 0
python3 consent_revocation_receipt_guard.py samples/planted.json  # خروج 1
python3 consent_revocation_receipt_guard.py samples/absent.json   # خروج 2
python3 -m unittest test_consent_revocation_receipt_guard -v
sha256sum -c MANIFEST.sha256
```

`MANIFEST.sha256` يغطي الملفات الأساسية الخمسة، و`MANIFEST.json` يسرد ستة
(عدا نفسه) بأحجامها وبصماتها.

NOT TESTED:
- BLOCKED: مراجعة Muse 20 وقبول Leader وبوابة I-00 والدمج، وإلغاء موافقة
  حقيقي على جهاز وصدق الفاعل/النطاق مقابل سجل إنتاجي (شكل واتساق داخلي فقط).
- NOT DONE YET: ربط الحارس بخط إنتاجي (مالكه Leader عند القبول)، ومراجعة
  I-437 كغير منفذ عند تسليم Muse 5.
