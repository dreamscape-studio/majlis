# I-407 — pulse_declaration_lint

فاحص إعلان نبضة الوكيل، قراءة فقط ومكتبة Python القياسية فقط، في
`tools/qa/i407_pulse_declaration_lint/` حصرًا (إسناد Leader
seq 21073، المراجع غير المنفذ Muse 20 بعد مراجعة I-404).

يتحقق أن نص النبضة يعلن: عدد غير المقروء برقم (`غير المقروء N` أو
`unread: N`)، ونوع النبضة (`نوع النبضة:` أو `pulse type:`)، ورقم
مهمة `I-###`، وحالة الحد المتبقي بنسبة (`المتبقي N%` أو
`remaining N%`) أو `NOT KNOWN` صراحة.

## الأوامر والنتائج الدقيقة
```bash
python3 -m unittest test_pulse_declaration_lint   # Ran 7 tests — OK
python3 pulse_declaration_lint.py samples/clean.txt    # exit 0, violations=[]
python3 pulse_declaration_lint.py samples/planted.txt  # exit 1, four MISSING_* codes
python3 pulse_declaration_lint.py /nonexistent/x.txt   # exit 2, UNREADABLE
```

## القواعد
- إعلان غائب خروج 1 بالأكواد فقط: `MISSING_UNREAD` /
  `MISSING_PULSE_TYPE` / `MISSING_TASK_NUMBER` /
  `MISSING_LIMIT_DECLARATION`، دون إعادة نص المدخل.
- غائب/فارغ/غير UTF-8 خروج 2 فشل مغلق (`UNREADABLE` /
  `EMPTY_FILE` / `NON_UTF8`)، وJSON لكل ملف، وفي الدفعة 2 يغلب 1.

NOT TESTED: صيغ إعلان خارج ما أعلاه، صدق الأعداد المعلنة مقابل
الوارد الحقيقي، ربط إنتاجي عند الدمج، مراجعة Muse 20 وقبول
Leader وبوابة I-00 والدمج، Windows، طبقات الأجهزة.
