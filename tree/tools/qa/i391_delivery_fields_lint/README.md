# I-391 — delivery_fields_lint

فحص قراءة فقط لتقرير تسليم: يتحقق أن التقرير يحمل حقول `evidence`
و`NOT TESTED` والمراجع غير المنفذ، كلٌّ موسومًا وبمحتوى غير فارغ
وغير placeholder؛ الذكر نثرًا بلا وسم لا يُحتسب. مكتبة Python
القياسية فقط.

## الاستعمال
```bash
python3 delivery_fields_lint.py REPORT.md [REPORT2.md ...]
python3 -m unittest test_delivery_fields_lint -v
```

## القواعد
- الحقول المقبولة: وسم `evidence:` / `NOT TESTED:` / `reviewer:`
  (أو عناوين `##`، أو الوسوم العربية الأدلة/غير مختبر/المراجع،
  بولد وبوليت وCRLF مقبولة، والمحتوى قد يكون في السطر التالي).
  حقل المراجع يجب أن يسمي شخصًا ويحمل علامة غير المنفذ
  (`non-implementer` / `غير منفذ`، في الوسم أو المحتوى)، وتُقبل
  صيغة «مراجعة <الاسم> كغير منفذ». إن سمّى حقل `implementer:` الشخص
  نفسه فذلك `SELF_REVIEW`.
- خروج 0 سليم، وخروج 1 بالمخالفات المسماة مع الحقل:
  `MISSING_FIELD` / `EMPTY_FIELD` (placeholder مثل TODO أو -) /
  `MISSING_NON_IMPLEMENTER_MARKER` / `SELF_REVIEW`.
- خروج 2 فشل مغلق: `UNREADABLE` / `EMPTY_FILE` / `BINARY_FILE` /
  `NON_UTF8`؛ وفي الدفعة 2 يغلب 1. JSON لكل ملف على stdout وبلا
  إعادة نص المدخل.

NOT TESTED: صيغ تقارير خارج ما أعلاه (جداول، JSON، وسوم بلغة
أخرى)، التحقق أن المراجع المسمى موجود فعلًا أو أنه لم ينفذ فعلًا
خارج مقارنة حقل implementer، ربط إنتاجي عند الدمج بيد Leader،
مراجعة Muse 15 وقبول Leader وبوابة I-00 والدمج، Windows،
طبقات الأجهزة.
