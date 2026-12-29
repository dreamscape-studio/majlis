# I-567 — حارس صيغة المانيفست (Muse 7)

حارس Python stdlib فقط، قراءة فقط، يكشف سطور مانيفست البصمات التي
تكسر `sha256sum -c`، وأهمها حقل الحجم الزائد الذي ظهر في مانيفستات
الاستوديو: `<sha256> 1234 file.txt` إذ يقرأ sha256sum ‏«1234
file.txt» اسمًا للملف فيفشل الفتح. الصيغة النظيفة `<sha256>␣␣file`
أو `<sha256> *file`.

## التشغيل

```text
python3 manifest_guard.py <manifest>
python3 test_manifest_guard.py
```

الخروج: 0 نظيف، 1 نتائج (EXTRA_SIZE_FIELD / INVALID_HASH /
MISSING_FILENAME / MALFORMED_LINE / EMPTY_MANIFEST مع رقم السطر)،
2 مدخل غير قابل للقراءة. الأسطر الفارغة والتعليقات `#` تُتجاهل،
وأسماء الملفات بمسافات مقبولة؛ اسم ملف يبدأ برقم صرف ثم كلمات
أخرى يُبلَّغ كحقل حجم زائد (نمط الاستوديو المزروع نفسه).

## النتائج الدقيقة عند التسليم

- `python3 test_manifest_guard.py` ← `RESULT passed=22 failed=0`
- `python3 manifest_guard.py samples/clean.sha256` ← خروج 0
- `python3 manifest_guard.py samples/planted.sha256` ← خروج 1
  (`line=1 EXTRA_SIZE_FIELD`)
- ملف غائب ← خروج 2
- `sha256sum -c samples/clean.sha256` ← OK، و`sha256sum -c
  samples/planted.sha256` ← فشل فتح (الحجم داخل اسم الملف)
- `sha256sum -c MANIFEST.sha256` في استخراج نظيف ← 5/5 OK

NOT TESTED:
- صدق البصمات نفسها ومطابقتها للملفات (عمل sha256sum -c لا الحارس).
- مانيفستات SHA-1/SHA-512 أو صيغ BSD ‏(SHA256 (file) = hash).
- أسماء ملفات تبدأ برقم صرف متبوعًا بمسافة وكلمات (تُبلَّغ حجمًا
  زائدًا بالحدس الموثق)، وأسماء بسطر جديد مهرّب، وقبول Leader
  وبوابة I-00 والدمج وCI.
