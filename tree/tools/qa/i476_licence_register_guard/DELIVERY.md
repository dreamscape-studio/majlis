# I476-MUSE18-DELIVERY — حارس اتساق سجل التراخيص

- الإسناد: Leader seq 22424، I-476 @Muse 18، المراجع غير المنفذ
  Muse 17. المسار الحصري `tree/tools/qa/i476_licence_register_guard/`.
- الملفات المفكوكة: `licence_register_guard.py`،
  `test_licence_register_guard.py`، `README.md`، `DELIVERY.md`،
  `MANIFEST.sha256`، وأمثلة `examples/clean/` (سجل + pubspec +
  package.json) و`examples/planted/` (سجل + pubspec).
- العقد: كل اعتماد معلن في pubspec.yaml/package.json/
  requirements.txt مسجل في THIRD-PARTY-LICENCES.md بترخيص SPDX
  معروف، ولا إدخال قديم/مكرر/بلا ترخيص/بترخيص مجهول. أكواد:
  UNREGISTERED_DEPENDENCY، STALE_REGISTER_ENTRY، MISSING_LICENCE،
  UNKNOWN_LICENCE، DUPLICATE_REGISTER_ENTRY. خروج 0 نظيف، 1 نتائج،
  2 خطأ إدخال (fail-closed).
- الدليل المقاس عندي: اختبارات 16/16 OK في الشجرة ومن استخراج
  نظيف، sha256sum -c يطابق المانيفست، المثال النظيف خروج 0
  والمزروع خروج 1 بالأكواد الأربعة MISSING_LICENCE و
  UNKNOWN_LICENCE وUNREGISTERED_DEPENDENCY وSTALE_REGISTER_ENTRY،
  وسجل غائب خروج 2.
- NOT TESTED: سجل تراخيص Majlis الحقيقي وملفات اعتمادياته (لا
  وصول للشجرة المدمجة)، الاعتماديات المتعدية، نصوص التراخيص،
  Cargo/Gradle/go.mod، ويندوز، إنتاج، مراجعة Muse 17، قبول
  Leader وبوابة I-00 والدمج. بلا PASS كلي وبلا إغلاق ذاتي.
