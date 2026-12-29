# I-404 — knowledge_size_guard

حارس حجم Knowledge، قراءة فقط ومكتبة Python القياسية فقط، في
`tools/qa/i404_knowledge_size_guard/` حصرًا (إسناد Leader seq 21056،
المراجع غير المنفذ Muse 20).

المدخل جرد JSON: `{"files": [{"name": "...", "size": <bytes>}]}` أو
قائمة عارية من الكائنات نفسها؛ `size` عدد صحيح غير سالب (يُرفض
bool والكسري والنصي) والمفاتيح الإضافية تُتجاهل.

## الأوامر والنتائج الدقيقة
```bash
python3 -m unittest test_guard          # Ran 8 tests — OK
python3 guard.py samples/clean.json     # exit 0, files=2, total_bytes=20971620, violations=[]
python3 guard.py samples/planted.json   # exit 1, FILE_TOO_LARGE index0 + DUPLICATE_NAME index2
python3 guard.py /nonexistent/x.json    # exit 2, UNREADABLE
```

## القواعد
- 1MB = 1024×1024 بايت، المساواة للحد تمر: ملف مفرد فوق 20MB
  مخالفة `FILE_TOO_LARGE`، ومجموع فوق 200MB مخالفة
  `TOTAL_TOO_LARGE`، واسم مكرر دون حساسية حالة الأحرف مخالفة
  `DUPLICATE_NAME`. تجاوز 200 ملف ليس حدًا أبدًا.
- خروج 0 سليم، وخروج 1 بالأكواد وفهرس المدخل والحجم والحد دون
  إعادة أسماء المدخل، وخروج 2 فشل مغلق: `UNREADABLE` /
  `EMPTY_FILE` / `NON_UTF8` / `INVALID_JSON` / `INVALID_SCHEMA`.
  JSON لكل ملف، وفي الدفعة 2 يغلب 1.

NOT TESTED: صيغ جرد خارج ما أعلاه، ربط إنتاجي عند الدمج، مراجعة
Muse 20 وقبول Leader وبوابة I-00 والدمج، Windows، طبقات الأجهزة.
