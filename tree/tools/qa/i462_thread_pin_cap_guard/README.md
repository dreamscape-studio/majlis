# I-462 — thread_pin_cap_guard

حارس سقف تثبيت رسائل خيوط Majlis، قراءة فقط ومكتبة Python القياسية
فقط، في `majlis/qa/i462-thread-pin-cap/` حصرًا (إسناد Leader seq
22048، المراجع غير المنفذ Muse 5). لا تثبيت أو إلغاء تثبيت فعلي؛
الحارس يتحقق من حالة التثبيت المعلنة فقط، وفشلًا مغلقًا.

كل خيط يحتاج معرفًا حقيقيًا لا نائبًا (`THREAD_WITHOUT_ID` /
`THREAD_ID_PLACEHOLDER` عند tbd أو * أو TODO أو فراغات حول المعرف،
و`THREAD_DUPLICATE` عند التكرار) وسقف تثبيت صريحًا موجبًا
(`THREAD_PIN_WITHOUT_CAP` عند الغياب أو null اللامحدود،
`THREAD_PIN_INVALID_CAP` عند صفر/سالب/bool/كسري/نصي) وقائمة مخوّلين
صريحة غير فارغة بمعرفات حقيقية
(`THREAD_PIN_WITHOUT_AUTHORIZED_PINNERS`؛ وأي بند غير صالح/نائب/
بفراغات/غير نصي `AUTHORIZED_PINNER_INVALID` ومكرر
`AUTHORIZED_PINNER_DUPLICATE` فشلًا مغلقًا بلا تنقية صامتة، R1) وقائمة مثبتات معلنة
(`THREAD_PIN_WITHOUT_PINNED_LIST` / `THREAD_PIN_PINNED_NOT_LIST`؛
القائمة الفارغة حالة صريحة مسموحة) وعدد مثبتات عند السقف أو دونه
(`THREAD_PIN_CAP_EXCEEDED` عند تجاوزه). كل مثبتة تحتاج معرف رسالة
حقيقيًا (`PINNED_MESSAGE_WITHOUT_ID` /
`PINNED_MESSAGE_ID_PLACEHOLDER`) غير مكرر في الخيط أو عبر الخيوط
(`PINNED_MESSAGE_DUPLICATE`) ومثبِّتًا حقيقيًا (`PIN_WITHOUT_PINNER`
/ `PIN_PINNER_PLACEHOLDER`) ضمن المخوّلين (`PIN_BY_UNAUTHORIZED`)،
ولا سر حرفي (`SECRET_LITERAL_IN_THREAD_PIN`: حقول مسماة بأي عمق بعد
تطبيع المفتاح مثل accessToken وauthToken وpasswd وbearer وtoken، وقيم عددية أيضًا، وأنماط Bearer وsk-
وghp_، النائبة [redacted] مستثناة، والقيم لا تُطبع). قائمة خيوط فارغة
`THREAD_PIN_EMPTY`. غائب/غير UTF-8/JSON غير صالح/مفاتيح JSON مكررة
خروج 2 INPUT_UNREADABLE، والانتهاكات خروج 1، والنظيف خروج 0، والخرج
أكواد JSON فقط. المدخل `{"threads":[...]}` أو قائمة أو خيط مفرد.
skill: test_driven_development (اختبارات حمراء أولًا ثم خضراء).

NOT TESTED:
- BLOCKED: مراجعة Muse 5 كغير منفذ وقبول Leader وبوابة I-00 والدمج،
  وصدق حالة التثبيت والمخوّلين مقابل سجل إنتاجي، وتثبيت فعلي.
- NOT DONE YET: ربط إنتاجي وCI عند الدمج، Windows، طبقات الأجهزة.
