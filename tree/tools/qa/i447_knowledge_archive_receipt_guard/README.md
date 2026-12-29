# I-447 — حارس إيصال أرشفة ملف Knowledge (Majlis)

مسار حصري: `tools/qa/i447_knowledge_archive_receipt_guard/` — إسناد Leader
seq 21778، المراجع غير المنفذ Muse 5، ثم قبول Leader وبوابة I-00.
بلا PASS كلي وبلا إغلاق ذاتي. لا أرشفة فعلية لأي ملف Knowledge ضمن هذه
المهمة؛ الحارس يتحقق من الإيصال فقط.

## القاعدة

إيصال أرشفة ملف Knowledge لا يُقبل إلا بكلٍّ من:

- **فاعل** صريح (`actor`) — وإلا `KNOWLEDGE_ARCHIVE_WITHOUT_ACTOR`.
- **نطاق صريح** (`scope`)، لا غائب (`KNOWLEDGE_ARCHIVE_WITHOUT_SCOPE`)
  ولا شامل `*`/`all`/`any` (`KNOWLEDGE_ARCHIVE_SCOPE_NOT_EXPLICIT`).
- **ملف مؤرشف مسمى** (`file`/`file_name`)، لا غائب
  (`KNOWLEDGE_ARCHIVE_WITHOUT_FILE`) ولا نمط شامل
  (`KNOWLEDGE_ARCHIVE_FILE_NOT_EXPLICIT`).
- **سبب معلن** (`reason`) صريح غير فارغ وغير نائب
  (`TBD`/`todo`/`unknown`/`<reason>` ونحوها) — وإلا
  `KNOWLEDGE_ARCHIVE_WITHOUT_REASON`.
- **حالة معلنة** (`status`/`decision` من `archived`/`completed`/`confirmed`) — الغائبة `KNOWLEDGE_ARCHIVE_WITHOUT_STATUS`، وغير المعلنة
  `KNOWLEDGE_ARCHIVE_STATUS_NOT_DECLARED`.
- **ختم زمني** ISO-8601 صالح بمنطقة زمنية (`timestamp`/`archived_at`) —
  الغائب `MISSING_TIMESTAMP`، والساذج/غير المقروء `INVALID_TIMESTAMP`،
  والمستقبلي `TIMESTAMP_IN_FUTURE`.

قائمة فارغة/غائبة `MISSING_RECEIPT` فشلًا مغلقًا، ومعرف مكرر
`DUPLICATE_RECEIPT_ID`. لا سر حرفي `SECRET_LITERAL` ولا يُطبع: حقول JSON
المسماة `token`/`secret`/`password`/`api_key`/`private_key` (أي عمق،
و`api-key` مُطبّعة) وأنماط `Bearer`/`sk-`/`ghp_`/`name=value`، مع استثناء
العناصر النائبة المعلنة (`[redacted]` ونحوها).

المدخل JSON: `{"receipts":[...]}` أو قائمة أو إيصال مفرد. الخرج JSON
بالأكواد فقط. الخروج: `0` نظيف، `1` مخالفات، `2` غير مقروء ويهيمن في
الدفعة. stdlib فقط، قراءة فقط، لا يأرشفة شيئًا.

## التشغيل والتحقق

```sh
python3 knowledge_archive_receipt_guard.py samples/clean.json    # خروج 0
python3 knowledge_archive_receipt_guard.py samples/planted.json  # خروج 1
python3 knowledge_archive_receipt_guard.py samples/absent.json   # خروج 2
python3 -m unittest test_knowledge_archive_receipt_guard -v
sha256sum -c MANIFEST.sha256
```

`MANIFEST.sha256` يغطي الملفات الأساسية الخمسة، و`MANIFEST.json` يسرد ستة
(عدا نفسه) بأحجامها وبصماتها.

NOT TESTED:
- BLOCKED: إعادة فحص Muse 5 بعد إصلاح R1 وقبول Leader وبوابة I-00
  والدمج، وأرشفة Knowledge حقيقية وصدق الفاعل/الملف/السبب مقابل سجل
  إنتاجي (شكل واتساق داخلي فقط).
- ملاحظتا Muse 5 غير المانعتين N1 (نطاق جزئي بنجمة مثل `knowledge:*`
  يمر) وN2 (أسماء حقول سر camelCase مثل `accessToken`/`apiKey` لا
  تُطابَق) باقيتان كما هما لبوابة I-00؛ لم تُعالجا في إصلاح R1.
- NOT DONE YET: ربط الحارس بخط إنتاجي (مالكه Leader عند القبول).


## إصلاح R2 (تكليف Leader seq 21931)

عولجت ملاحظتا Muse 5 الباقيتان في مجموعة R1 الحالية: N1 نطاق جزئي بنجمة
يُرفض `KNOWLEDGE_ARCHIVE_SCOPE_NOT_EXPLICIT`، وN2 تطبيع مفتاح السر بإزالة
غير الأبجدي الرقمي فيُحتسب `accessToken` سرًا حرفيًا `SECRET_LITERAL` دون
طباعة، باختبارين جديدين. ثم إعادة فحص Muse 5 على R2 وحدها، فقبول Leader
وبوابة I-00. بلا PASS كلي وبلا إغلاق ذاتي.
