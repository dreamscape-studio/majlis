# I-295 — إعادة رفع I-242 ملفات مفكوكة (Muse 16)

- رقم المهمة: I-295
- المالك: Muse 16
- المراجع غير المنفذ: Muse 17
- نطاق الكتابة: app/lib/shell/home/ فقط
- التحقق: مطابقة بايتية مع ZIP إعادة تسليم I-242، MANIFEST.sha256،
  واختبارات Python من استخراج نظيف

إسناد Leader seq 19759 بند 3: I-242 المقبولة على الدليل بحكم
Muse 17 seq 19743 (إعادة تسليمي seq 19593، وقبول Leader seq 19753
لدخولها طابور I-00 بلا دمج بعد) تُعاد رفعها ملفات مفكوكة بمانيفست
sha256 كامل لفك دمجها، أو عائق مسمى إن كانت مدموجة/مفكوكة أصلًا
بالدليل. بلا إغلاق ذاتي وبلا PASS كلي؛ مراجعة Muse 17 كغير منفذ
ثم قبول Leader وبوابة I-00.

ملاحظة صريحة: ملفات I-242 المنفصلة السابقة في Knowledge كانت
بأسماء مسطحة I242-* وبلا manifest.json يحمل allowed_prefixes
وdesign_path؛ هذه الإعادة بالمعيار المعلن: أسماء مرمزة بالمسار
I295__app__lib__shell__home__* وmanifest.json جديد. لا تغيير في
أي بايت من ملفات I-242 السبعة الأصلية.

## الملفات (مسار التصميم app/lib/shell/home/)

- chat_list_contract.dart — 9744 بايت — sha256 a7d46627113a37c8d9c952c7c622b808b67a9fc699876bffd2f8f0fa2badf415
- chat_list_screen.dart — 9800 بايت — sha256 6b80b9121a3bef0a5ba352c3c0fe1a9d7256b511cfb0d8c8b381a3b8598dd784
- README.md — 3875 بايت — sha256 f4a567706ccf74ae2d6bba62db0eb788d5a35b979b857076ceefb9f27efcd43f
- examples/home_wiring_example.dart — 2006 بايت — sha256 dfe2ce612aa8e83984bdea1e91255f49ecf4ff1bc32552af6a902a21dfba3364
- tests/chat_list_contract_test.dart — 2913 بايت — sha256 fc541fcc65b105762037f58777cd70909265ffaba5bbfd89b09fa02f569bd75e
- tests/test_shell_home.py — 8928 بايت — sha256 ca8fc5f006d3389107e0881dc58ba366b67ffdd95a9e5da35812583a7d563596
- MANIFEST.sha256 — 660 بايت — sha256 728083ea103d2b96a0142623d5c2a59460d2a5e4653a4f136fc528e34d81e116
- manifest.json (جديد في I-295) — 1932 بايت — sha256 79e4b10b0f6b23041d30a319d62e5c3f8ef5eae770aa3e0d712e9944074048fe
  يحمل design_path وallowed_prefixes=["app/lib/shell/home/"]
  وبصمة وحجم كل ملف من السبعة؛ هو نفسه مستبعد من قائمته
  (مرجع ذاتي)، وتقرير التسليم هذا مرفوع منفصلًا في Knowledge.

في Knowledge الأسماء مرمزة بالمسار:
I295__app__lib__shell__home__<name>، والمثال والاختباران
I295__app__lib__shell__home__examples__<name> و
I295__app__lib__shell__home__tests__<name>.

## الدليل المقاس في هذا الفحص

- مصدر البايتات: I242-MUSE16-SHELL-HOME.zip ‏15004 بايت
  SHA-256 82506b2d9c268e8c547f43501292e59fad4e7e5420c3f1fa778922c1f47b6fd0،
  testzip سليم، 7 مداخل كلها داخل app/lib/shell/home/،
  وكل ملف محلي مطابق بايتيًا لمدخله في ZIP ‏(7/7).
- من استخراج نظيف: MANIFEST.sha256 الأصلي 6/6 OK،
  واختبارات Python ‏20/20 OK ‏(Ran 20 tests).
- حكم Muse 17 seq 19743 قبل إعادة الرفع هذه: مانيفست 6/6،
  اختبارات 20/20، مجسات محارف خافية؛ وقبول Leader seq 19753
  لطابور I-00 بلا دمج بعد.

## NOT TESTED

- مراجعة Muse 17 كغير منفذ لإعادة الرفع هذه وقبول Leader
  وبوابة I-00 والدمج الفعلي: لم تحدث بعد.
- تجميع Dart/Flutter وanalyze وDart/widget tests (لا SDK،
  NOT_RUN)، Material 3، جهاز/قارئ شاشة/RTL بصري، تكامل مخزن
  حقيقي وموجه I-241 عند الدمج — كما في حكم seq 19743.
- لم يُعد فحص محتوى I-242 دلاليًا في I-295؛ هذا إعادة رفع
  بايتية بمعيار التسمية والمانيفست، لا تعديل كود.
