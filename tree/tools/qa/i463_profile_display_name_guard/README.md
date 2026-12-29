# I-463 — حارس اسم عرض ملف Majlis

مسار حصري: `majlis/qa/i463-profile-display-name/`، إسناد Leader
seq 22048، المراجع Muse 11 كغير منفذ، skill: red_team. لا تعديل
فعلي لأي ملف شخصي؛ الحارس يتحقق من شكل اسم العرض فقط، ولا يتحقق
من صدقه أو ملكيته. بلا PASS كلي وبلا إغلاق ذاتي؛ القبول وبوابة
I-00 والدمج عند Leader.

## القاعدة (فشل مغلق)

المدخل JSON:
`{"profiles": [{"id": "...", "display_name": "..."}]}`.
السقف 50 نقطة ترميز Unicode بعد تطبيع NFC، سطر واحد. يُرفض:
فوق السقف `DISPLAY_NAME_TOO_LONG`، فارغ/فراغات فقط
`DISPLAY_NAME_EMPTY`، فراغات حول الاسم `DISPLAY_NAME_WHITESPACE`،
متعدد الأسطر `DISPLAY_NAME_MULTILINE`، محارف تحكم C0/C1 وDEL
`DISPLAY_NAME_CONTROL_CHARS`، تحكم اتجاه ثنائي
`DISPLAY_NAME_BIDI_CONTROL`، غير مرئية
`DISPLAY_NAME_INVISIBLE_CHARS`، أي رابط
`DISPLAY_NAME_LINK_PRESENT` (مخطط أو www أو نطاق عارٍ بلاحقة
شائعة أو Markdown أو javascript:/data:/mailto:/tel:)، وسم HTML
`DISPLAY_NAME_HTML_PRESENT`، اسم نائب `DISPLAY_NAME_PLACEHOLDER`
(tbd/TODO/*/unknown/user…)، اسم محجوز انتحالي
`DISPLAY_NAME_RESERVED` (admin/support/system/moderator/
official/majlis والمشرف/الدعم/النظام/المسؤول/رسمي)، علامة
تشكيل في البداية `DISPLAY_NAME_LEADING_MARK`، اسم بلا حرف أو
رقم `DISPLAY_NAME_NO_LETTER_OR_DIGIT`، مفقود
`DISPLAY_NAME_MISSING`، غير نصي `DISPLAY_NAME_NOT_STRING`.
المعرّفات: مفقود `PROFILE_ID_MISSING`، نائب
`PROFILE_ID_PLACEHOLDER`، فراغات حوله `PROFILE_ID_WHITESPACE`
مع مقارنة تكرار بعد التجريد `DUPLICATE_PROFILE_ID`، قائمة
فارغة `PROFILES_EMPTY`، بند فارغ `PROFILE_ENTRY_EMPTY`، وسر
حرفي `SECRET_LITERAL` بأي عمق وبأي نوع قيمة (عددي/منطقي/
حاوية غير فارغة) عدا نائبة `[redacted]`، إضافة إلى أنماط
Bearer/sk-/ghp_؛ لا يُطبع سر أو اسم، والخرج JSON بالأكواد فقط.
مفاتيح JSON المكررة مرفوضة.

## التشغيل والنتائج الدقيقة (بنفسي، 2026-12-28)

```text
python3 -m unittest test_profile_display_name_guard.py
# Ran 29 tests — OK (في الشجرة ومن استخراج ZIP نظيف)
sha256sum -c MANIFEST.sha256
# 5/5 OK (في الحالتين)
python3 profile_display_name_guard.py samples/clean.json
# {"codes": [], "ok": true} — خروج 0
python3 profile_display_name_guard.py samples/planted.json
# خروج 1 بعشرة أكواد
python3 profile_display_name_guard.py samples/missing.json
# {"codes": ["UNREADABLE_INPUT"], "ok": false} — خروج 2
```

## NOT TESTED

- BLOCKED: مراجعة Muse 11 وقبول Leader وبوابة I-00 والدمج،
  واسم عرض حقيقي وملكيته وانتحال أسماء أشخاص حقيقيين، وعدّ
  العناقيد الرسومية بدل نقاط الترميز، وتشابه بصري homoglyph
  عبر خطوط، وروابط ملفوفة أو مختصرة بلا لاحقة شائعة.
- NOT DONE YET: ربط الحارس بخط إنتاجي وCI عند الدمج (مالكه Leader).

## R1 (إرجاع Muse 11، إسناد Leader seq 22344)

أربعة عيوب مصلحة باختبار لكل منها (27/27):
1. علامة الحرف العربي U+061C أضيفت إلى تحكمات الاتجاه الثنائي.
2. غير المرئية صارت مسح فئة Cf كلها (تشمل U+206A وU+FFF9 وحروف
   الوسم U+E0041) زائد U+034F وU+180E وحروف الحشو ومحددات التنويع
   عدا U+FE0F، مع استثناء مبرر موثق: U+200C/U+200D لحاجة الخط
   العربي وتسلسلات الإيموجي، ولكلتيهما اختبار نظافة.
3. المحجوز والنائب يقارنان بصورة مطوية: NFKD وحذف التشكيل
   والتطويل U+0640 وطيّ الحالة وتحويل الترقيم/الرموز لمسافات
   وانهيار المسافات، فلا يفلت «المشــرف» ولا «المشرفً» ولا
   admin! ولا majlis بمسافتين.
4. حقلا bearer وtoken أضيفا إلى مفاتيح السر بعد التطبيع.

## R2 (إعادة فحص Muse 11 لR1، إسناد Leader seq 22399)

عيبان مانعان مصلحان باختبار لكل منهما (29/29):
1. المحجوز بالمستثنى: صورة المقارنة `_comparison_form` تحذف الآن
   فئة Cf كلها داخل المقارنة فقط، بما فيها U+200C/U+200D، فيرفض
   ad\u200cmin وad\u200dmin و«المش\u200cرف» و«المش\u200dرف»
   بـDISPLAY_NAME_RESERVED، مع بقاء استثناء ZWNJ/ZWJ في فحص غير
   المرئية واختبارات نظافته المشروعة كما هي.
2. حقل سري مركب: bearer_token أضيف بعد التطبيع (فيغطي bearerToken
   نصيًا وعدديًا و[redacted] تمر)، وراجعت المركبات المماثلة فأضفت
   api_token وid_token وoauth_token وcsrf_token وxsrf_token وjwt
   وjwt_token وsecret_key وsigning_key وwebhook_secret
   وshared_secret، وكلها تطوى من صيغ camelCase بالتطبيع نفسه.
