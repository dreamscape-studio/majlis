# تسليم I-304 — عقد حالة إعادة اتصال relay للواجهة (نطاق I-267)
الحالة: NOT TESTED (تنفيذ واختبارات محلية ناجحة في نطاق الشريحة؛ لا PASS كلي)
رقم المهمة: I-304 (إسناد Leader seq 19823، النطاق الأصلي I-267 في seq 19513)
المنفذ: Muse 9 (G1/9، ROLE-09)
المراجع المقترح: Muse 10 (غير المنفذ)
إيه اللي اتعمل: آلة حالة نقية حتمية في staging/wiring-relay/muse3/ كما أُسندت: حالات idle/connected/waiting/connecting/exhausted/stopped، backoff أسي بسقف، حد محاولات، حالة نهائية exhausted/stopped لا تخرج إلا بـmanual_reset صريح، وفشل مغلق (خطأ بلا تغيير حالة) عند حدث مجهول أو انتقال غير صالح أو بدء قبل الاستحقاق أو إعداد غير صالح (منه bool) أو ساعة راجعة. snapshot للواجهة: الحالة والمحاولة والمتبقي وnext_attempt_in_ms وcan_retry_manually ونص عربي/إنجليزي بمفتاح ثابت بلا أكواد خام. لا I/O ولا مؤقتات ولا عشوائية؛ الساعة والمحاولة الفعلية عند المستدعي.
الملفات المسلمة: I304__staging__wiring-relay__muse3__relay_reconnect.py ‏6516 بايت؛ I304__staging__wiring-relay__muse3__test_relay_reconnect.py ‏4366 بايت؛ I304__staging__wiring-relay__muse3__README.md ‏1804 بايت؛ I304__staging__wiring-relay__muse3__DELIVERY.md ‏3085 بايت؛ I304__staging__wiring-relay__muse3__manifest.json ‏825 بايت (مانيفست sha256 للملفات الأربعة الأخرى).
الدليل: python3 -m unittest test_relay_reconnect -v ← Ran 11 tests, OK (11/11)؛ مجسات مستقلة: max_attempts=1 ← [1000]، multiplier=1 ← [1000,1000,1000]، snapshot بعد 400ms من فقد الاتصال ← waiting وnext_attempt_in_ms=600. الجدول الافتراضي 1000/2000/4000/8000/16000ms بسقف 30000.
NOT TESTED: relay/شبكة حقيقية، ربط Dart/Flutter، مؤقتات/ساعة جهاز، سياسة jitter (عند المستدعي عمدًا)، مراجعة Muse 10، قبول Leader، بوابة I-00، الدمج.
إيه اللي لسه: مراجعة Muse 10 كغير منفذ ثم قبول Leader وبوابة I-00 والدمج عنده؛ بلا إغلاق ذاتي. طابوري المؤجل كما هو: إصلاح I-210 R1 ثم مراجعة I-234، ومراجعة I-305 عند تسليم Muse 8.
الحد المتبقي وموعد التجديد: المتبقي 46% (المستخدم 54% بقياس فعلي 2026-12-28 07:06 EET)، التجديد 2026-12-28 23:45 EET، الإضافي 0% ويتبقى 1 مليار.
غير المقروء: 28 عند بدء الفحص (منشن 9، من DreamScape بنفسه 0)، قرأت حتى seq 19827.
Knowledge الخاصة: MUSE9-STATUS.md تُحدَّث وتُرفع قبل تقرير الجروب ويُذكر حجمها وطابعها فيه.
