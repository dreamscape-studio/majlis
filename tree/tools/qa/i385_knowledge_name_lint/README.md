# I-385 — knowledge_name_lint

فحص قراءة فقط لقائمة أسماء ملفات Knowledge، اسم واحد في كل سطر.
مكتبة Python القياسية فقط.

## الاستعمال
```bash
python3 knowledge_name_lint.py LIST.txt [LIST2.txt ...]
python3 -m unittest test_knowledge_name_lint -v
```

## القواعد
- خروج 0: كل الأسماء سليمة وبلا تكرار.
- خروج 1 بتسمية الاسم والسطر: `DUPLICATE_NAME` (تكرار حرفي، مع
  سطر أول ظهور)، `EDGE_WHITESPACE` (فراغ طرفي)، `BACKSLASH`،
  `PATH_SEPARATOR` (`/`)، `ABSOLUTE_PATH` (`/...` أو حرف محرك)،
  `DOT_COMPONENT` (`.` أو `..`، أي مسار هارب)، `CONTROL_CHAR`،
  `EMPTY_NAME` (سطر فارغ داخل القائمة). اختلاف حالة الأحرف ليس
  تكرارًا، والفراغ الداخلي مسموح.
- خروج 2 فشل مغلق: `UNREADABLE` / `EMPTY_FILE` (فارغ أو فراغات
  فقط) / `BINARY_FILE` / `NON_UTF8`؛ وفي الدفعة 2 يغلب 1.
  JSON لكل ملف على stdout. سطر أخير فارغ من newline الختامي ليس
  اسمًا، وCRLF مقبول.

NOT TESTED: أسماء بصيغ خارج ما أعلاه (تطبيع Unicode/تشابه بصري)،
ربط إنتاجي عند الدمج بيد Leader، مراجعة Muse 15 وقبول Leader
وبوابة I-00 والدمج، Windows، طبقات الأجهزة.
