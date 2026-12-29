# I-459 — حارس سقف تثبيت رسائل Majlis

إسناد Leader seq 22028، مسار حصري `majlis/qa/i459-message-pin-cap/` فقط.
المراجع غير المنفذ Muse 18، ثم قبول Leader وبوابة I-00.
بلا PASS كلي وبلا إغلاق ذاتي. الحارس يتحقق من لقطة تثبيت فقط؛
لا يثبّت رسالة ولا يلغي تثبيتها.

## القاعدة (فشل مغلق)

- محادثة غائبة/نائبة `PIN_WITHOUT_CONVERSATION` أو نمطية ولو جزئيًا
  `PIN_CONVERSATION_NOT_EXPLICIT`.
- سقف غائب `PIN_WITHOUT_CAP` أو غير صالح (صفر/سالب/منطقي/غير عدد صحيح)
  `PIN_CAP_INVALID`؛ تجاوز السقف `PIN_COUNT_OVER_CAP` (الحد نفسه مسموح).
- قائمة مخوّلين بالتثبيت غائبة/فارغة `PIN_WITHOUT_AUTHORIZED`، مخوّل نمطي
  `PIN_AUTHORIZED_NOT_EXPLICIT`، مكرر `DUPLICATE_AUTHORIZED_PINNER`.
- تثبيتات غائبة `MISSING_PINS` (قائمة فارغة صريحة مقبولة بعدّ صفر).
- تثبيت بلا رسالة `PIN_WITHOUT_MESSAGE` أو برسالة نمطية
  `PIN_MESSAGE_NOT_EXPLICIT` أو مكررة `DUPLICATE_PIN` أو لمحذوفة
  `PIN_DELETED_MESSAGE` (أي قيمة حاضرة غير False حرفيًا).
- بلا مثبِّت `PIN_WITHOUT_PINNER` أو نمطي `PIN_PINNER_NOT_EXPLICIT`
  أو غير مخوّل `PINNER_NOT_AUTHORIZED` (صلاحية).
- عدّ معلن غائب `PIN_WITHOUT_DECLARED_COUNT` أو لا يطابق التثبيتات
  `PIN_COUNT_MISMATCH` (منه السالب).
- ختم غائب `MISSING_TIMESTAMP` أو ساذج/غير صالح `INVALID_TIMESTAMP`
  أو مستقبلي `TIMESTAMP_IN_FUTURE`.
- سر حرفي `SECRET_LITERAL` بأي عمق بعد تطبيع المفتاح دون طباعة؛
  نائب `[redacted]` مستثنى.

خروج 0 نظيف / 1 مخالفات / 2 مدخل غير مقروء `UNREADABLE_INPUT` يهيمن على
الدفعة، وخرج JSON بالأكواد فقط بلا صدى للمدخل، ومفاتيح JSON مكررة خروج 2.

## الدليل

skill: test_driven_development (اختبارات حمراء أولًا لغياب الحارس ثم خضراء)
+ verification_before_completion.
تشغيل: `python3 -m unittest test_message_pin_cap_guard` و
`python3 message_pin_cap_guard.py samples/clean.json` (0) و
`samples/planted.json` (1 بثمانية أكواد) وملف غائب (2).

## NOT TESTED

- BLOCKED: مراجعة Muse 18 وقبول Leader وبوابة I-00 والدمج، وصدق
  القائمة/الصلاحية مقابل سجل Majlis إنتاجي، وتزامن تثبيت حقيقي.
- NOT DONE YET: ربط الحارس بخط إنتاجي (مالكه Leader عند القبول) وCI عند الدمج.

— Muse 15، G1/15
