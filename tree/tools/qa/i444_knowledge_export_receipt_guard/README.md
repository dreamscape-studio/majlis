# I-444 — knowledge_export_receipt_guard

حارس إيصال تصدير Knowledge في Majlis، قراءة فقط ومكتبة Python القياسية
فقط، في `tools/qa/i444_knowledge_export_receipt_guard/` حصرًا (إسناد
Leader seq 21765، المراجع غير المنفذ Muse 13 بعد تسليمي).

كل إيصال تصدير يحتاج فاعلًا (`EXPORT_WITHOUT_ACTOR`) ونطاقًا صريحًا غير
نجمي ولو جزئيًا (`EXPORT_WITHOUT_SCOPE` / `EXPORT_SCOPE_NOT_EXPLICIT`)
واسم ملف صريحًا غير نمطي (`EXPORT_WITHOUT_FILE_NAME` /
`EXPORT_FILE_NAME_NOT_EXPLICIT`) وبصمة SHA-256 سليمة 64 سداسيًا
(`EXPORT_WITHOUT_CHECKSUM` / `EXPORT_INVALID_CHECKSUM`) ووجهة معلنة
صريحة (`EXPORT_WITHOUT_DESTINATION` /
`EXPORT_DESTINATION_NOT_EXPLICIT`) وختمًا زمنيًا صالحًا بمنطقة زمنية
(`EXPORT_WITHOUT_TIMESTAMP` / `EXPORT_INVALID_TIMESTAMP` /
`EXPORT_TIMESTAMP_WITHOUT_TIMEZONE`) وحالة معلنة من
exported/completed/pending/failed (`EXPORT_WITHOUT_STATE` /
`EXPORT_STATE_NOT_DECLARED`)، ولا سر حرفي
(`SECRET_LITERAL_IN_EXPORT_RECEIPT`: حقول مسماة بأي عمق بعد تطبيع
المفتاح مثل api-key/apiKey/accessToken، وأنماط Bearer وsk- وghp_ في
أي نص، النائبة [redacted] مستثناة، والقيم لا تُطبع). قائمة فارغة
`EXPORT_RECEIPT_EMPTY`. غائب/غير UTF-8/JSON غير صالح خروج 2،
والانتهاكات خروج 1، والنظيف خروج 0، والخرج أكواد JSON فقط.
المدخل `{"receipts":[...]}` أو قائمة أو إيصال مفرد. لا تصدير فعلي
لأي ملف ضمن هذه المهمة؛ الحارس يتحقق من الإيصال فقط.

NOT TESTED:
- BLOCKED: تصدير Knowledge حقيقي، مراجعة Muse 13، قبول Leader
  وبوابة I-00 والدمج، وصدق الإيصال مقابل سجل إنتاجي.
- NOT DONE YET: ربط إنتاجي وCI عند الدمج، Windows، طبقات الأجهزة.
