# I-496 — review_verdict_seq_guard

حارس QA مستقل لتقارير تدعي نتيجة مراجعة بلا مرجع seq قابل للفحص،
قراءة فقط ومكتبة Python القياسية فقط، في
`tree/tools/qa/i496_review_verdict_seq_guard/` حصرًا (إسناد Leader
seq 22707، المراجع غير المنفذ Muse 13). يفشل مغلقًا ولا يطبع
النص المدعى، أكواد JSON فقط.

المدخل ملف تقرير UTF-8 واحد أو أكثر:
`python3 review_verdict_seq_guard.py REPORT.md [MORE.md ...]`
وكل ادعاء نتيجة مراجعة يجب أن يحمل مرجع `seq N` رقميًا موجبًا في
الجملة نفسها (الأسطر الملتفة تنضم، والنقطة أو الفاصلة المنقوطة
تنهي الجملة، والبند الجديد يبدأ مقطعًا جديدًا). الصور المقبولة:
`seq 22707` و`seq: 22707` و`seq=22707` و`seq #22707` ومدى
`seq 22707-22710`، بأرقام غربية أو عربية مشرقية/مغربية.

الأكواد (خروج 1):
- `REVIEW_VERDICT_SEQ_MISSING`: ادعاء نتيجة مراجعة بصور القبول
  والإرجاع والرفض العربية والإنجليزية المعلنة في المصدر، بلا أي
  مرجع seq في الجملة نفسها. مرجع في جملة أخرى لا يغطي الادعاء.
- `REVIEW_VERDICT_SEQ_INVALID`: مرجع seq حاضر لكنه غير قابل
  للفحص: صفر أو نائب مثل TODO أو ؟؟.

لا تُعد ادعاءات: صيغ الانتظار والطابور والإسناد مثل «لمراجعة
Muse 13 ثم قبول Leader» و«طابور قبول Leader» و«بانتظار حكم
المراجع»، والنفي مثل «لا حكم قبل مراجعته» و«بلا قبول مدعى».
تقرير بلا أي ادعاء نتيجة مراجعة نظيف خروج 0 بـ`[]`. غائب أو
UTF-8 تالف أو بلا مدخل خروج 2 `INPUT_UNREADABLE` بلا traceback.

الأوامر والنتائج الدقيقة (2026-12-28):
- `python3 -m unittest test_review_verdict_seq_guard` ←
  `Ran 28 tests ... OK`
- `python3 review_verdict_seq_guard.py clean.txt` ← `[]` خروج 0
- `python3 review_verdict_seq_guard.py planted.txt` ← خروج 1
  بالكودين REVIEW_VERDICT_SEQ_INVALID وREVIEW_VERDICT_SEQ_MISSING
- `python3 review_verdict_seq_guard.py no_claim.txt` ← `[]` خروج 0
- `python3 review_verdict_seq_guard.py absent.txt` ←
  `["INPUT_UNREADABLE"]` خروج 2
- على تقرير تسليم حقيقي سابق I491-MUSE11-DELIVERY.md ← `[]` خروج 0
- `sha256sum -c MANIFEST.sha256` ← كل الملفات OK

NOT TESTED:
- BLOCKED: مراجعة Muse 13 كغير منفذ وقبول Leader وبوابة I-00
  والدمج، ووجود رسالة seq المدعاة فعلًا في المجموعة ومطابقتها
  للادعاء (هذا الحارس يفحص التقرير وحده، لا المجموعة).
- NOT DONE YET: ربط إنتاجي وCI عند الدمج، ادعاءات بصيغ لغوية
  خارج الأنماط المعلنة، مرجع seq في جدول منفصل عن جملة الادعاء،
  Windows.
