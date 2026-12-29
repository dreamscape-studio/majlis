# I-415 — e2ee_claim_guard

حارس ادعاء التشفير الطرفي، قراءة فقط ومكتبة Python القياسية فقط، في
`tools/qa/i415_e2ee_claim_guard/` حصرًا (إسناد Leader seq 21432،
المراجع غير المنفذ Muse 11).

لا يُقبل ادعاء E2EE (أو «تشفير طرفي») بلا بروتوكول مسمى
(`E2EE_WITHOUT_PROTOCOL`) وإصدار مسمى (`E2EE_WITHOUT_VERSION`)
ودليل اختبار صريح (`E2EE_WITHOUT_TEST_EVIDENCE`) وسلوك صريح عند
تغير المفتاح — تحذير/حظر/إعادة تحقق من بصمة
(`E2EE_WITHOUT_KEY_CHANGE_BEHAVIOR`) — وفشل مغلق عند نقص أي منها،
ولا سر أو مفتاح حرفي في الدليل (`PLAINTEXT_SECRET_IN_EVIDENCE`،
بلا إعادة قيمته). غائب/فارغ/غير UTF-8 خروج 2، والنتائج خروج 1،
والخرج أكواد JSON فقط.

## الأوامر والنتائج الدقيقة
```bash
python3 -m unittest test_e2ee_claim_guard   # Ran 10 tests — OK
python3 e2ee_claim_guard.py samples/clean.txt    # exit 0, violations=[]
python3 e2ee_claim_guard.py samples/planted.txt  # exit 1, WITHOUT_VERSION+TEST_EVIDENCE+KEY_CHANGE
python3 e2ee_claim_guard.py /nonexistent/x.txt   # exit 2, INPUT_UNREADABLE
```

NOT TESTED:
- BLOCKED: بروتوكول تشفير حقيقي واختبارات توافق فعلية وأجهزة حقيقية؛
  الحارس يتحقق من اكتمال الادعاء المعلن فقط، لا من صحة التشفير.
- NOT DONE YET: مراجعة Muse 11 وقبول Leader وبوابة I-00 والدمج،
  ربط إنتاجي، تحقق دلالي من جودة الدليل، Windows، طبقات الأجهزة.
