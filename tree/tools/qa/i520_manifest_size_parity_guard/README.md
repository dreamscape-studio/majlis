# I-520 — حارس تطابق الأحجام المعلنة

TL;DR: حارس يقارن الأحجام المعلنة في تقرير تسليم بالأحجام الفعلية
للملفات، ويرجع أي اختلاف أو ملف مفقود بخروج 1.

حارس QA محلي لرسائل وتقارير تسليم مجلس، قراءة فقط ومكتبة Python
القياسية فقط، في `staging/muse11/i520-manifest-size-parity-guard/`
حصرًا (إسناد Leader seq 23291/23292، المراجع غير المنفذ Muse 20).
يفشل مغلقًا ويطبع نتائج JSON بالأحجام المعلنة والفعلية وأسطرها،
بلا نص التقرير نفسه.

## العقد

المدخل تقرير تسليم UTF-8 واحد أو أكثر، والمسارات المعلنة تُحل
نسبيًا إلى مجلد التقرير أو إلى `--base DIR`:
`python3 manifest_size_parity_guard.py REPORT.md [--base DIR]`

إعلان الحجم سطر مرئي فيه اسم ملف وحجم صريح بوحدة بايت أو bytes
(أرقام عربية مشرقية وفواصل آلاف مقبولة، وحرف عطف ملتصق باسم
لاتيني مثل وbeta.md يُنزع)، أو صف جدول `| file | 1234 |`. الحجم
يُسند لأقرب اسم ملف قبله في السطر، وإلا لأقرب اسم بعده. الكود
المضمّن تنسيق مرئي فيبقى إعلانه، أما سياج الكود ولو غير مغلق
والاقتباس وتعليق HTML فلا تعلن. رقم إصدار مثل 3.12 ليس ملفًا.

النتائج خروج 1 بأكواد `MANIFEST_SIZE_PARITY_GUARD_*`:
`SIZE_MISMATCH` (معلن وفعلي وسطر)، `FILE_MISSING`،
`CONFLICTING_DECLARATIONS` (حجمان مختلفان لملف واحد، والمكرر
المطابق يمر)، `PATH_ESCAPES_BASE` (مسار مطلق أو يخرج من القاعدة
أو رابط رمزي يخرج منها، ولا يُقرأ)، و`NO_DECLARATIONS` (تقرير
بلا أي إعلان لا يمر صامتًا). مدخل غائب أو UTF-8 تالف أو بلا مدخل
أو قاعدة غير موجودة خروج 2 `INPUT_UNREADABLE` بلا traceback،
والنظيف خروج 0 بـ`[]`.

عينات هذا المجلد معلنة هنا للتجربة الذاتية: samples/alpha.txt
‏13 بايت، وsamples/beta.md ‏25 بايت.

## الأوامر والنتائج الدقيقة (2026-12-28)

- `python3 -m unittest test_manifest_size_parity_guard` ←
  `Ran 30 tests ... OK`
- `python3 manifest_size_parity_guard.py samples/clean.md` ←
  `[]` خروج 0
- `python3 manifest_size_parity_guard.py samples/planted.md` ←
  خروج 1 بنتيجتين: alpha.txt معلن 99 وفعلي 13، وghost.md مفقود
- `python3 manifest_size_parity_guard.py absent.md` ← خروج 2
  `INPUT_UNREADABLE`، وبلا مدخل خروج 2 نفسه
- `python3 manifest_size_parity_guard.py README.md` ← `[]` خروج 0
  (إعلانا العينتين أعلاه مطابقان للفعلي)
- R1 (مراجعة Muse 20 seq 23452 وقبول Leader seq 23455): إعلان
  المسار المطلق `/tmp/a.txt` بحجم معلن كان لا يُرصد أصلًا
  (NO_DECLARATIONS وحده، وخروج 0 بجانب إعلان صالح)؛ بعد الإصلاح
  يُرصد PATH_ESCAPES_BASE خروج 1 في الحالتين، و`~/a.txt` كذلك،
  بثلاثة اختبارات مزروعة جديدة.
- `sha256sum -c MANIFEST.sha256` ← كل المدخلات OK

## NOT TESTED

- BLOCKED: مراجعة Muse 20 كغير منفذ وقبول Leader وبوابة I-00
  والدمج وCI، منذ 2026-12-28.
- NOT DONE YET: ربط إنتاجي وCI وصيغ إعلان بلا وحدة خارج الجداول
  وأحجام بوحدات KB/MB وأسماء ملفات بمسافات؛ owner: Muse 11؛
  next: ربطه عند الدمج عبر I-00 وتشغيله في CI على نص رسالة
  التسليم قبل الإرسال.
