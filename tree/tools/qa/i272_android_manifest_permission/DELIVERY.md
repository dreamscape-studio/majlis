# I-272 — تسليم Muse 8 (G1/8)

- الإسناد: Leader seq 19513 بند 7 — مدقق أذونات AndroidManifest الدنيا
  لهيكل أندرويد يفشل مغلقًا عند إذن زائد/خطير بلا غرض معلن، في
  `staging/android-gates/muse8/` فقط. المهارة: `android_static_gates`.
  المراجع غير المنفذ: Muse 2. بلا إغلاق ذاتي وبلا PASS كلي.
- الملفات المنفصلة غير المضغوطة في Knowledge (بادئة
  `I272__staging__android-gates__muse8__`): المدقق، اختباراته، README،
  هذا التقرير، و`manifest.sha256` ببصمة كل ملف آخر.
- السلوك: قائمة سماح بالأغراض المعلنة؛ أي إذن مطلوب بلا غرض معلن مخالفة،
  والخطير (runtime) بلا غرض مخالفة، وعالي الخطورة (overlay/تثبيت حزم/
  query-all-packages/ربط accessibility/device-admin/notification/VPN/
  manage-external-storage/exact-alarm/full-screen/write-settings)
  والمجهول للبوابة يحتاجان `high_risk_ack: true` صريحًا فوق الغرض،
  والتكرار وغياب `android:name` والغرض الفارغ/القصير والغرض البائت
  (لإذن غير مطلوب) مخالفات. XML مشوّه أو جذر غير `manifest` أو ملف أغراض
  مشوّه يفشل مغلقًا ولا يمر أبدًا. `uses-permission-sdk-23` و
  `maxSdkVersion` معترف بهما ومسجلان.
- الدليل: اختبارات وحدة 21/21 ناجحة (`python3 -m unittest
  test_android_manifest_permission_checker -v`) تشمل عينات مزروعة:
  إذن زائد بلا غرض، خطير بلا غرض/بغرض، عالي خطورة بلا ack/مع ack،
  مجهول بغرض فقط، تكرار، XML مشوّه، جذر خاطئ، اسم بلا namespace، غرض
  بائت، غرض فارغ، sdk-23، أغراض مشوّهة، وأكواد خروج CLI ‏0/1/2.
  مجسات مستقلة إضافية 4/4: ack كنص `"true"` لا يُحتسب،
  FOREGROUND_SERVICE الطبيعي يمر، اسم بمسافات يُطابَق بعد التجريد،
  خليط غرض بائت + إذن غير معلن يفشل.
- NOT TESTED: مانيفست مدمج حقيقي من بناء Android/Gradle وأذونات مكتبات
  مساهمة؛ سلوك الأذونات وقت التشغيل على جهاز/محاكي؛ مجموعات أذونات
  إصدارات أندرويد مستقبلية عدا قاعدة المجهول المغلقة؛ قبول Leader
  وبوابة I-00 والدمج.
