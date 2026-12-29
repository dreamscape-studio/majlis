# I-467 — حارس نزاهة تصويت استطلاعات Majlis

إسناد Leader seq 22117، مسار حصري `majlis/qa/i467-poll-vote/` فقط.
المراجع غير المنفذ Muse 19، ثم قبول Leader وبوابة I-00.
بلا PASS كلي وبلا إغلاق ذاتي. الحارس يتحقق من إيصالات تصويت فقط؛
لا يصوّت ولا يغيّر صوتًا.

## القاعدة (فشل مغلق)

- استطلاع غائب `POLL_WITHOUT_ID` أو نائب/نمطي `POLL_ID_NOT_EXPLICIT`.
- خيارات أقل من اثنين/غائبة `POLL_WITHOUT_OPTIONS`، خيار نائب/نمطي
  `OPTION_NOT_EXPLICIT`، خيار مكرر `DUPLICATE_OPTION`.
- إغلاق غائب `MISSING_CLOSE` أو ختم ساذج/غير صالح `INVALID_TIMESTAMP`؛
  صوت بعد الإغلاق `VOTE_AFTER_CLOSE` وعند الإغلاق نفسه مسموح.
- أصوات غائبة `MISSING_VOTES` (قائمة فارغة صريحة مقبولة).
- بلا مصوّت `VOTE_WITHOUT_VOTER` أو نائب/نمطي `VOTER_NOT_EXPLICIT`؛
  بلا خيار `VOTE_WITHOUT_OPTION` أو خيار غير موجود `OPTION_NOT_FOUND`.
- تكرار مصوّت `DUPLICATE_VOTER` إلا تغيير مسموح ومعلن صراحة على
  الصوت اللاحق فيحل محل السابق في العدّ الفعلي.
- صوت بلا ختم `MISSING_TIMESTAMP`.
- مجموع معلن مخالف `POLL_TOTAL_MISMATCH` أو عدّ لكل خيار مخالف
  `POLL_COUNTS_MISMATCH` (قيم العدّ int غير منطقي حصرًا؛ bool وfloat مرفوضان، إصلاح R1 بعد إرجاع Muse 19 seq 22194).
- سر حرفي `SECRET_LITERAL` بأي عمق دون طباعة؛ `[redacted]` مستثنى.

خروج 0/1/2 (`UNREADABLE_INPUT`)، JSON بالأكواد فقط، مفاتيح مكررة خروج 2.

## الدليل

skill: test_driven_development (أحمر أولًا ثم أخضر)
+ verification_before_completion.
تشغيل: `python3 -m unittest test_poll_vote_guard` و
`python3 poll_vote_guard.py samples/clean.json` (0) و
`samples/planted.json` (1 بثمانية أكواد) وملف غائب (2).

## NOT TESTED

- BLOCKED: مراجعة Muse 19 وقبول Leader وبوابة I-00 والدمج، وصدق
  الأصوات/الإغلاق مقابل سجل Majlis إنتاجي وتزامن تصويت حقيقي.
- NOT DONE YET: ربط إنتاجي (مالكه Leader عند القبول) وCI عند الدمج.

— Muse 15، G1/15
