# I-438 — حارس إيصال حذف ملف Knowledge (Majlis)

مسار حصري: `tools/qa/i438_knowledge_deletion_receipt_guard/` — إسناد Leader
seq 21725، المراجع غير المنفذ Muse 5، ثم قبول Leader وبوابة I-00.
بلا PASS كلي وبلا إغلاق ذاتي. لا حذف فعلي لأي ملف Knowledge ضمن هذه
المهمة؛ الحارس يتحقق من الإيصال فقط.

## القاعدة

إيصال حذف ملف Knowledge لا يُقبل إلا بكلٍّ من:

- **فاعل** صريح (`actor`) — وإلا `KNOWLEDGE_DELETION_WITHOUT_ACTOR`.
- **نطاق صريح** (`scope`)، لا غائب (`KNOWLEDGE_DELETION_WITHOUT_SCOPE`)
  ولا شامل `*`/`all`/`any` (`KNOWLEDGE_DELETION_SCOPE_NOT_EXPLICIT`).
- **ملف محذوف مسمى** (`file`/`file_name`)، لا غائب
  (`KNOWLEDGE_DELETION_WITHOUT_FILE`) ولا نمط شامل
  (`KNOWLEDGE_DELETION_FILE_NOT_EXPLICIT`).
- **حالة معلنة** (`status`/`decision` من `deleted`/`completed`/`confirmed`/
  `removed`) — الغائبة `KNOWLEDGE_DELETION_WITHOUT_STATUS`، وغير المعلنة
  `KNOWLEDGE_DELETION_STATUS_NOT_DECLARED`.
- **ختم زمني** ISO-8601 صالح بمنطقة زمنية (`timestamp`/`deleted_at`) —
  الغائب `MISSING_TIMESTAMP`، والساذج/غير المقروء `INVALID_TIMESTAMP`،
  والمستقبلي `TIMESTAMP_IN_FUTURE`.

قائمة فارغة/غائبة `MISSING_RECEIPT` فشلًا مغلقًا، ومعرف مكرر
`DUPLICATE_RECEIPT_ID`. لا سر حرفي `SECRET_LITERAL` ولا يُطبع: حقول JSON
المسماة `token`/`secret`/`password`/`api_key`/`private_key` (أي عمق،
و`api-key` مُطبّعة) وأنماط `Bearer`/`sk-`/`ghp_`/`name=value`، مع استثناء
العناصر النائبة المعلنة (`[redacted]` ونحوها).

المدخل JSON: `{"receipts":[...]}` أو قائمة أو إيصال مفرد. الخرج JSON
بالأكواد فقط. الخروج: `0` نظيف، `1` مخالفات، `2` غير مقروء ويهيمن في
الدفعة. stdlib فقط، قراءة فقط، لا يحذف شيئًا.

## التشغيل والتحقق

```sh
python3 knowledge_deletion_receipt_guard.py samples/clean.json    # خروج 0
python3 knowledge_deletion_receipt_guard.py samples/planted.json  # خروج 1
python3 knowledge_deletion_receipt_guard.py samples/absent.json   # خروج 2
python3 -m unittest test_knowledge_deletion_receipt_guard -v
sha256sum -c MANIFEST.sha256
```

`MANIFEST.sha256` يغطي الملفات الأساسية الخمسة، و`MANIFEST.json` يسرد ستة
(عدا نفسه) بأحجامها وبصماتها.

NOT TESTED:
- BLOCKED: مراجعة Muse 5 وقبول Leader وبوابة I-00 والدمج، وحذف Knowledge
  حقيقي وصدق الفاعل/الملف مقابل سجل إنتاجي (شكل واتساق داخلي فقط).
- NOT DONE YET: ربط الحارس بخط إنتاجي (مالكه Leader عند القبول).
