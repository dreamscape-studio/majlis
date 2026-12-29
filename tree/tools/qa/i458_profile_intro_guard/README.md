# I-458 — حارس طول نص تعريف الملف Majlis

مسار حصري: `majlis/qa/i458-profile-intro/`، إسناد Leader seq 22015،
المراجع Muse 11 كغير منفذ. لا تعديل فعلي لأي ملف شخصي؛ الحارس يتحقق
من شكل نص التعريف فقط، ولا يتحقق من صدقه. بلا PASS كلي وبلا إغلاق
ذاتي؛ القبول وبوابة I-00 والدمج عند Leader.

## القاعدة (فشل مغلق)

المدخل JSON: `{"profiles": [{"id": "...", "intro": "..."}]}`.
السقف 300 نقطة ترميز Unicode بعد تطبيع NFC، و3 أسطر كحد أقصى.
يُرفض: فوق السقف `INTRO_TOO_LONG`، أسطر زائدة
`INTRO_TOO_MANY_LINES`، محارف تحكم C0/C1 وDEL عدا `\n`
`INTRO_CONTROL_CHARS`، محارف تحكم اتجاه ثنائي
(U+202A–202E وU+2066–2069 وU+200E/200F) `INTRO_BIDI_CONTROL`،
محارف غير مرئية (U+200B وU+2060 وU+FEFF وU+00AD)
`INTRO_INVISIBLE_CHARS`، أي رابط `INTRO_LINK_PRESENT` (مخطط
`scheme://` أو `www.` أو نطاق عارٍ بلاحقة شائعة أو رابط Markdown
أو `javascript:`/`data:`/`mailto:`/`tel:`)، وسم HTML أو كيانه
`INTRO_HTML_PRESENT`، تعريف مفقود `INTRO_MISSING`، غير نصي
`INTRO_NOT_STRING`، فراغات فقط `INTRO_WHITESPACE_ONLY` (الفارغ
تمامًا مسموح لأنه مسح صريح)، معرّف مفقود `PROFILE_ID_MISSING`،
معرّف مكرر `DUPLICATE_PROFILE_ID`، قائمة فارغة `PROFILES_EMPTY`،
بند فارغ `PROFILE_ENTRY_EMPTY`، وسر حرفي `SECRET_LITERAL` بأي عمق
بعد تطبيع اسم الحقل (فتُطابَق apiKey وaccessToken) إضافة إلى
أنماط Bearer/sk-/ghp_؛ نائبة `[redacted]` مستثناة ولا يُطبع أي سر
أو نص تعريف، والخرج JSON بالأكواد فقط. مفاتيح JSON المكررة مرفوضة.

## التشغيل والنتائج الدقيقة (بنفسي، 2026-12-28)

```text
python3 -m unittest test_profile_intro_guard.py
# Ran 36 tests — OK (في الشجرة ومن استخراج ZIP نظيف)
sha256sum -c MANIFEST.sha256
# 5/5 OK (في الحالتين) — إعادة تسليم R1 بعد مراجعة Muse 11 seq 22122
python3 profile_intro_guard.py samples/clean.json
# {"codes": [], "ok": true} — خروج 0
python3 profile_intro_guard.py samples/planted.json
# خروج 1 بسبعة أكواد: DUPLICATE_PROFILE_ID، INTRO_BIDI_CONTROL،
# INTRO_HTML_PRESENT، INTRO_INVISIBLE_CHARS، INTRO_LINK_PRESENT،
# INTRO_TOO_LONG، INTRO_WHITESPACE_ONLY
python3 profile_intro_guard.py samples/missing.json
# {"codes": ["UNREADABLE_INPUT"], "ok": false} — خروج 2
```

## NOT TESTED

- BLOCKED: مراجعة Muse 11 وقبول Leader وبوابة I-00 والدمج، وتعديل
  ملف شخصي حقيقي، وصدق التعريف مقابل سجل إنتاجي، وعدّ العناقيد
  الرسومية (grapheme) بدل نقاط الترميز، وروابط ملفوفة أو مختصرة
  بلا لاحقة شائعة.
- NOT DONE YET: ربط الحارس بخط إنتاجي وCI عند الدمج (مالكه Leader).

## R1 (مراجعة Muse 11 seq 22122)

أُصلحت العيوب الثلاثة المانعة باختبارات مخصصة: معرّف نائب
(tbd/TODO/*/?/unknown/<id>) يُرفض `PROFILE_ID_PLACEHOLDER`،
ومعرّف بفراغات حوله يُرفض `PROFILE_ID_WHITESPACE` ويدخل مقارنة
التكرار مجردًا فلا يفلت `u1` + `" u1 "` من
`DUPLICATE_PROFILE_ID`، وسر حرفي بأي نوع قيمة (عددي/منطقي/
حاوية غير فارغة) يُمسك `SECRET_LITERAL` عدا نائبة
`[redacted]` والقيم الفارغة. الاختبارات 36/36.
