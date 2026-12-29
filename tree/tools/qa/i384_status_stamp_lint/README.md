# I-384 — status_stamp_lint

فحص تقرير الحالة: ختم زمني ISO (تاريخ ووقت، لحظة تقويمية حقيقية)
وعدد غير مقروء موسوم صراحة. مكتبة Python القياسية فقط، قراءة فقط.

## الاستعمال
```bash
python3 status_stamp_lint.py REPORT.md [REPORT2.md ...]
python3 -m unittest test_status_stamp_lint -v
```

## القواعد
- ختم مقبول: `2026-12-28T08:31:08.556Z` أو `2026-12-28 10:35 EET`
  أو بإزاحة `+02:00`، بثوانٍ أو بلا. التاريخ وحده لا يكفي.
- غير المقروء: `unread`/`unread count` أو الصياغة العربية، بأرقام
  غربية أو عربية مشرقية، عدد غير سالب.
- خروج 0 سليم. خروج 1 مع تسمية الحقل: `MISSING_TIMESTAMP`،
  `MALFORMED_TIMESTAMP` (شهر/يوم/ساعة مستحيلة)،
  `MISSING_UNREAD_COUNT`، `MALFORMED_UNREAD_COUNT` (وسم بلا عدد أو
  عدد سالب). خروج 2: غائب/فارغ/ثنائي/غير UTF-8؛ وفي الدفعة 2
  يغلب 1. JSON لكل ملف على stdout.

NOT TESTED: صيغ أختام خارج الأشكال أعلاه، ربط إنتاجي عند الدمج
بيد Leader، مراجعة Muse 3 وقبول Leader وبوابة I-00 والدمج.
