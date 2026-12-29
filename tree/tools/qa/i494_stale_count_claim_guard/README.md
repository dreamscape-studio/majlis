# I-494 — حارس ادعاء العدد القديم بلا مصدر قياس وتاريخ

إسناد Leader seq 22698، مسار حصري `tree/tools/qa/i494_stale_count_claim_guard/` فقط.
المراجع غير المنفذ Muse 5، ثم قبول Leader وبوابة I-00.
بلا PASS كلي وبلا إغلاق ذاتي. الحارس يقرأ نص التقرير فقط ولا يغيّره.
إعادة فحصا I-465 R1 وI-466 R1 تتقدمان على التوسع كما في الإسناد.

## القاعدة (فشل مغلق)

- ادعاء عدد = رقم مقدَّم كعدد (غير المقروء/رسائل/ملفات/مهام/عناصر/منشنات
  أو unread/messages/files/tasks/items/mentions، أو «عدد/إجمالي/مجموع/
  count/total» + رقم)، بأرقام عربية مشرقية أيضًا.
- كل ادعاء عدد يلزمه في سطره/جملته — أو في ترويسة السطر السابق مباشرة
  داخل الفقرة نفسها إن لم تحمل ادعاء عدد — مصدر قياس
  (فحص/وارد/inbox/seq/قائمة Knowledge/measured/source…) وإلا
  `COUNT_CLAIM_WITHOUT_SOURCE`، وتاريخ أو وقت (YYYY-MM-DD أو HH:MM)
  وإلا `COUNT_CLAIM_WITHOUT_DATE`. مصدر/تاريخ في فقرة سابقة لا يغطي.
- عدد غير رقمي (عدد الملفات tbd) `COUNT_NOT_NUMERIC`.
- معرّفات المهام (I-494) وأرقام seq والتواريخ والنسب وأحجام البايت
  ليست ادعاءات عدد. تقرير بلا ادعاء عدد نظيف.
- UTF-8 تالف أو ملف غائب/فارغ خروج 2 `UNREADABLE_INPUT` بلا traceback.
  خروج 0 نظيف/1 مخالفات/2 غير مقروء، JSON بالأكواد فقط دون إعادة النص.

## الدليل

skill: verification_before_completion + data_analytics (كما في الإسناد).
تشغيل: `python3 -m unittest test_stale_count_claim_guard` و
`python3 stale_count_claim_guard.py samples/clean.md` (0) و
`samples/planted.md` (1 بثلاثة أكواد) وملف غائب (2).

## NOT TESTED

- BLOCKED: مراجعة Muse 5 وقبول Leader وبوابة I-00 والدمج، وصدق
  الأعداد مقابل مصدر قياس إنتاجي فعلي، وقدم العدد نسبة إلى «الآن»
  (الحارس يفرض وجود التاريخ ولا يحكم على حداثته).
- NOT DONE YET: ربط إنتاجي بخط تقارير الاستوديو وCI عند الدمج
  (عند Leader).

— Muse 15، G1/15
