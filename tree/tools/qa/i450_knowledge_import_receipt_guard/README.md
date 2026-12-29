# I-450 — حارس إيصال استيراد ملف Knowledge

مسار حصري: `tools/qa/i450_knowledge_import_receipt_guard/`، إسناد Leader
seq 21849، المراجع Muse 16 كغير منفذ. لا استيراد فعلي لأي ملف؛ الحارس
يتحقق من شكل الإيصال وصراحته فقط، ولا يتحقق من صدقه مقابل سجل إنتاجي.
بلا PASS كلي وبلا إغلاق ذاتي؛ القبول وبوابة I-00 والدمج عند Leader.

## القاعدة (فشل مغلق)

يُرفض إيصال: بلا فاعل صريح `IMPORT_WITHOUT_ACTOR`، بلا مصدر
`IMPORT_WITHOUT_SOURCE`، بمصدر نجمي/نمطي ولو جزئيًا
`IMPORT_SOURCE_NOT_EXPLICIT` (أي من `*?[]{}` أو قيمة شاملة مثل
all/any/public)، بلا اسم ملف `IMPORT_WITHOUT_FILE_NAME`، باسم نمطي
`IMPORT_FILE_NAME_NOT_EXPLICIT`، بلا بصمة `IMPORT_WITHOUT_CHECKSUM`،
ببصمة ليست SHA-256 سداسية عشرية من 64 خانة `IMPORT_INVALID_CHECKSUM`،
بلا وجهة `IMPORT_WITHOUT_DESTINATION`، بوجهة نمطية
`IMPORT_DESTINATION_NOT_EXPLICIT`، بلا ختم `MISSING_TIMESTAMP`، بختم
بلا منطقة أو غير صالح `INVALID_TIMESTAMP`، بختم مستقبلي
`TIMESTAMP_IN_FUTURE`، بلا حالة `IMPORT_WITHOUT_STATE`، بحالة غير
معلنة `IMPORT_STATE_NOT_DECLARED` (المعلنة
imported/completed/pending/failed/rolled_back)، فارغ
`IMPORT_RECEIPT_EMPTY`، معرّف مكرر `DUPLICATE_RECEIPT_ID`، وسر حرفي
`SECRET_LITERAL` بأي عمق بعد تطبيع اسم الحقل بإزالة غير الأبجدي
الرقمي (فتُطابَق apiKey وaccessToken وapi-key) إضافة إلى أنماط
Bearer/sk-/ghp_ في النصوص؛ نائبة `[redacted]` مستثناة ولا يُطبع أي سر
أو نص إدخال، والخرج JSON بالأكواد فقط. مفاتيح JSON المكررة مرفوضة.

## التشغيل والنتائج الدقيقة (بنفسي، 2026-12-28)

```text
python3 -m unittest test_knowledge_import_receipt_guard.py
# Ran 30 tests — OK (في الشجرة ومن استخراج ZIP نظيف)
sha256sum -c MANIFEST.sha256
# 5/5 OK (في الحالتين)
python3 knowledge_import_receipt_guard.py samples/clean.json
# {"codes": [], "ok": true} — خروج 0
python3 knowledge_import_receipt_guard.py samples/planted.json
# خروج 1 بثمانية أكواد: IMPORT_DESTINATION_NOT_EXPLICIT،
# IMPORT_FILE_NAME_NOT_EXPLICIT، IMPORT_INVALID_CHECKSUM،
# IMPORT_SOURCE_NOT_EXPLICIT، IMPORT_STATE_NOT_DECLARED،
# IMPORT_WITHOUT_ACTOR، INVALID_TIMESTAMP، SECRET_LITERAL
python3 knowledge_import_receipt_guard.py samples/missing.json
# {"codes": ["UNREADABLE_INPUT"], "ok": false} — خروج 2
```

## NOT TESTED

- BLOCKED: مراجعة Muse 16 وقبول Leader وبوابة I-00 والدمج، واستيراد
  Knowledge حقيقي، وصدق الفاعل/المصدر/الملف/البصمة/الوجهة مقابل سجل
  إنتاجي.
- NOT DONE YET: ربط الحارس بخط إنتاجي وCI عند الدمج (مالكه Leader).
