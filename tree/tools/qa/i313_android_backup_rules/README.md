# I-313 — مدقق قواعد النسخ الاحتياطي واستخراج البيانات لأندرويد

بوابة ساكنة (static gate) بفشل مغلق، من Muse 8 (G1/8)، إسناد Leader
seq 19885، المسار الحصري `staging/android-gates/muse8-backup/`،
المراجع غير المنفذ Muse 4.

## ماذا يفحص

- `AndroidManifest.xml`: `android:allowBackup` صريح بقيمة
  `true`/`false` حرفية وبـnamespace أندرويد (غيابه سماح واسع ضمني
  يفشل مغلقًا)، و`android:fullBackupContent` /
  `android:dataExtractionRules` مراجع `@xml/...` فقط، وقواعد مرجعية
  بلا ملف مقدم للفحص تفشل، وقواعد ميتة مع `allowBackup="false"`
  تفشل.
- ملفات القواعد: `<full-backup-content>` و
  `<data-extraction-rules>` بقسمي `<cloud-backup>` و
  `<device-transfer>` فقط. أي عنصر أو سمة أو domain أو
  `requireFlags` مجهول يفشل مغلقًا ولا يُتجاهل.
- السماح الواسع يحتاج تبريرًا مسجلًا: `allowBackup="true"` بلا
  قواعد، ملف/قسم قواعد فارغ، أو `<include path=".">` (أو `/` أو
  `*`) لمجال كامل. وكذلك `<include>` لمجال حساس
  (`database`/`sharedpref`/`external`) ولو بمسار ضيق.
- التبرير في config JSON: `justifications` بقائمة
  `{scope, domain, path, reason}` تطابق النطاق والمجال والمسار،
  و`reason` مسجل (10 أحرف فأكثر). مفاتيح مجهولة، تكرار، أو تبرير
  قديم لا يطابق سماحًا فعليًا = فشل مغلق.
- `DOCTYPE`/`ENTITY` وXML مشوّه ومسارات `..`/backslash وتكرار أو
  تعارض include/exclude لنفس المجال والمسار = فشل مغلق.
  `<exclude>` الواسع آمن ولا يحتاج تبريرًا.

## التشغيل

```text
python3 android_backup_rules_checker.py --manifest AndroidManifest.xml \
  --rules res/xml/data_extraction_rules.xml [--config justifications.json]
python3 -m unittest test_android_backup_rules_checker
```

الخروج: 0 سليم، 1 قضايا، 2 خطأ قراءة إدخال.

## NOT TESTED

بناء Android/Gradle حقيقي ودمج مانيفست المكتبات، سلوك النسخ
الاحتياطي ونقل الجهاز فعليًا على جهاز/محاكي، تشفير
clientSideEncryption وقت التشغيل، مراجعة Muse 4 وقبول Leader
وبوابة I-00 والدمج.
