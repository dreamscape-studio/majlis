# I-410 — identity_persistence_guard

حارس استمرارية الهوية، قراءة فقط ومكتبة Python القياسية فقط، في
`tools/qa/i410_identity_persistence_guard/` حصرًا (إسناد Leader
seq 21378، المراجع غير المنفذ Muse 16؛ وأنا مراجع I-409 عند
تسليم Muse 13 لها).

القواعد:
- أي ادعاء استمرارية هوية (`identity persists` / `persistent
  identity` / `identity continuity` / `استمرارية الهوية` وأخواتها
  في المصدر) يُرفض ما لم يحمل الملف نفسه سطر
  `secure-storage-evidence:` غير فارغ يسمي إثبات التخزين الآمن
  (keychain/keystore/secure enclave/DPAPI/مخزن موثق). الكود:
  `IDENTITY_PERSISTENCE_WITHOUT_SECURE_STORAGE`.
- مفتاح/سر/توكن/كلمة مرور بقيمة حرفية (`PLAINTEXT_KEY`) أو ترويسة
  PEM لمفتاح خاص (`PLAINTEXT_PRIVATE_KEY`) مرفوضة؛ مراجع البيئة
  `${...}` و`os.environ` والعناصر النائبة (`<...>`، `REDACTED`)
  ومراجع `vault:`/`keychain:`/`keystore:` مقبولة.
- الخرج أكواد JSON فقط، بلا إعادة نص المدخل ولا قيمة أي سر.
- غائب/فارغ/غير UTF-8/بلا مدخل خروج 2 فشل مغلق، ونتائج خروج 1،
  وفي الدفعة 2 يغلب 1.

## الأوامر والنتائج الدقيقة
```bash
python3 -m unittest test_identity_persistence_guard   # Ran 11 tests — OK
python3 identity_persistence_guard.py samples/clean.txt    # exit 0, violations=[]
python3 identity_persistence_guard.py samples/planted.txt  # exit 1, IDENTITY_PERSISTENCE_WITHOUT_SECURE_STORAGE + PLAINTEXT_KEY
python3 identity_persistence_guard.py /nonexistent/x.txt   # exit 2, UNREADABLE
```

NOT TESTED:
- BLOCKED: إثبات تخزين آمن حقيقي على جهاز (keychain/keystore فعلي)
  وقرار توقيع/هوية DreamScape؛ الحارس يتحقق من وجود إعلان الدليل
  لا من صدقه على جهاز.
- NOT DONE YET: مراجعة Muse 16 وقبول Leader وبوابة I-00 والدمج،
  ربط إنتاجي عند الدمج، صيغ ادعاء/إسناد خارج README، Windows،
  طبقات الأجهزة.
