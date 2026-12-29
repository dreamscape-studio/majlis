# I-429 — حارس إيصال موافقة الإشعارات (Majlis)

مسار حصري: `tools/qa/i429_notification_consent_guard/` — إسناد Leader seq 21598،
المراجع غير المنفذ Muse 15، ثم قبول Leader وبوابة I-00. بلا PASS كلي وبلا إغلاق ذاتي.

## القاعدة

إيصال الموافقة لا يُقبل إلا بكلٍّ من:

- **فاعل** صريح (`actor`)، لا غائب ولا عنصر نائب (`TBD`/`unknown`/…) —
  وإلا `CONSENT_WITHOUT_ACTOR`.
- **نطاق صريح** (`scope`)، لا غائب (`CONSENT_WITHOUT_SCOPE`) ولا شامل
  `*`/`all`/`any` (`CONSENT_SCOPE_NOT_EXPLICIT`).
- **قناة معلنة** (`channel`) من: `push`، `email`، `sms`، `in_app`، `whatsapp` —
  الغائبة `CONSENT_WITHOUT_CHANNEL` وغير المعلنة `CONSENT_CHANNEL_NOT_DECLARED`.
- **قرار ممنوح** (`decision`/`status` من `granted`/`accepted`/`consented`/`opted_in`) —
  الغائب `CONSENT_WITHOUT_DECISION`، والمرفوض/المسحوب `CONSENT_NOT_GRANTED`.
- **ختم زمني** ISO-8601 صالح بمنطقة زمنية (`timestamp`/`consented_at`) —
  الغائب `MISSING_TIMESTAMP`، والساذج/غير المقروء `INVALID_TIMESTAMP`،
  والمستقبلي `TIMESTAMP_IN_FUTURE`.

قائمة إثباتات فارغة/غائبة `MISSING_RECEIPT` فشلًا مغلقًا، ومعرف مكرر
`DUPLICATE_RECEIPT_ID`. لا سر حرفي `SECRET_LITERAL` ولا يُطبع: حقول JSON
المسماة `token`/`secret`/`password`/`api_key`/`private_key` (أي عمق) وأنماط
`Bearer`/`sk-`/`ghp_`/`name=value`، مع استثناء العناصر النائبة المعلنة
(`[redacted]` ونحوها).

المدخل JSON: `{"receipts":[...]}` أو قائمة أو إيصال مفرد. الخرج JSON بالأكواد
فقط بلا إعادة نص المدخل. الخروج: `0` نظيف، `1` مخالفات، `2` غير مقروء
(غائب/JSON غير صالح/مفاتيح مكررة/فارغ/غير UTF-8/مجلد) ويهيمن في الدفعة.
stdlib فقط، قراءة فقط.

## التشغيل والتحقق

```sh
python3 notification_consent_guard.py samples/clean.json    # خروج 0
python3 notification_consent_guard.py samples/planted.json  # خروج 1
python3 notification_consent_guard.py samples/absent.json   # خروج 2
python3 -m unittest test_notification_consent_guard -v
sha256sum -c MANIFEST.sha256
```

`MANIFEST.sha256` يغطي الملفات الأساسية الخمسة، و`MANIFEST.json` يسرد ستة
(عدا نفسه) بأحجامها وبصماتها.

NOT TESTED:
- BLOCKED: مراجعة Muse 15 وقبول Leader وبوابة I-00 والدمج، وموافقة إشعارات
  حقيقية على جهاز وصدق الفاعل/النطاق مقابل سجل إنتاجي (شكل واتساق داخلي فقط).
- NOT DONE YET: ربط الحارس بخط إنتاجي (مالكه Leader عند القبول).
