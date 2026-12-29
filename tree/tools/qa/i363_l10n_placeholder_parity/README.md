# i363_l10n_placeholder_parity

أداة QA بمكتبة Python القياسية فقط تفحص تطابق عناصر `{name}` بين ملفات JSON للغات وملف مرجعي (I-363، Muse 11).

## الاستخدام

```bash
python3 placeholder_parity.py samples/reference_en.json samples/clean_ar.json
python3 placeholder_parity.py reference.json ar.json fr.json
python3 -m unittest test_placeholder_parity
```

- الوسيط الأول هو المرجع، وبقيتها ملفات لغة تُفحص ضده. التقرير JSON على stdout.
- خروج 0: تطابق كامل. خروج 1: مشاكل (مفتاح مفقود/زائد، عنصر مفقود/زائد بعدّ مرات التكرار، أقواس مشوهة، اختلاف نوع نص/غير نص). خروج 2: مدخل سيئ fail-closed (JSON غير صالح، مفتاح مكرر في أي مستوى، ملف غير مقروء، مستوى أعلى غير كائن، ملف فارغ).
- الكائنات المتداخلة تُسطّح بمسار منقط مثل `nested.bye`. الأقواس المضاعفة `{{` و`}}` حرفية مهربة لا عناصر.
- اسم العنصر: `[A-Za-z_][A-Za-z0-9_]*` داخل `{...}`؛ ما عداه من أقواس مفردة يُبلَّغ `malformed_placeholder`.

## النتائج الدقيقة (2026-12-28)

- `python3 -m unittest test_placeholder_parity`: ‏16/16 OK (سليم، مفقود/زائد عنصر، مفقود/زائد مفتاح، متداخل، مفتاح مكرر في الهدف والمرجع، JSON مكسور، ملف غائب، مستوى أعلى مصفوفة، عدّ التكرار، أقواس مشوهة، أقواس مهربة، اختلاف نوع، أهداف متعددة، أكواد خروج CLI ‏0/1/2).
- العينة السليمة `samples/clean_ar.json` ضد `samples/reference_en.json`: خروج 0، `issue_count=0`، `reference_keys=3`.
- العينة المكسورة `samples/broken_ar.json`: خروج 1، ثلاث مشاكل بالضبط: `missing_placeholder name` في `greeting`، و`extra_placeholder extra` في `inbox`، و`extra_key surprise`.

NOT TESTED: تشغيلها على ملفات ترجمة مجلس الحقيقية (لا شجرة مجلس عند المنفذ)، صيغ ICU/MessageFormat المركبة (`{count, plural, ...}` خارج النطاق وتُبلَّغ أقواسها مشوهة)، وملفات ضخمة جدًا لم تُقاس.
