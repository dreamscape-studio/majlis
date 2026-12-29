# I-411 — حارس جاهزية طبقات الأجهزة (device layers guard)

إسناد Leader seq 21378، تنفيذ Muse 16 في `tools/qa/i411_device_layers_guard/` حصريًا، المراجع غير المنفذ Muse 20، ثم قبول Leader وبوابة I-00. بلا PASS كلي وبلا إغلاق ذاتي.

## القاعدة
- الطبقتان الدائمتان دائمًا: `github_actions` و`wasmdroid` — غياب أيٍّ منهما مخالفة.
- الطبقات الثلاث الأخيرة للمرحلة النهائية (`stage: "final"`) فقط: ادعاء PASS لها في مرحلة `always` مخالفة `FINAL_LAYER_EARLY`، وفي النهائي يجب أن تكون الخمس كلها PASS بدليل وإلا `FINAL_INCOMPLETE`.
- العدد يبقى `0/5` حتى دليل فعلي: `claimed_count` يجب أن يساوي عدد طبقات PASS ذات الدليل غير البديل، وإلا `COUNT_MISMATCH`. PASS بلا دليل (فارغ/TODO/TBD/-/none/قصير) مخالفة `PASS_WITHOUT_EVIDENCE`.
- أسماء الطبقات الثلاث الأخيرة يعلنها المُدخِل (لم تُخترع هنا)؛ المجموع خمس طبقات بالضبط.
- خروج 0 سليم، 1 مخالفات، 2 مدخل غير مقروء/JSON غير صالح/مفاتيح مكررة/فارغ/غير UTF-8/مجلد (فشل مغلق يهيمن في الدفعة). لا يُعاد أي نص من المدخل في الخرج؛ الطبقات الأخيرة تُسمى بفهرسها.

## الاستخدام
`python3 device_layers_guard.py [--format json] <declaration.json> [...]`
العينات: `samples/clean.json` (0/5، خروج 0) و`samples/planted.json` (ادعاء 5/5 وPASS بلا دليل وطبقة أخيرة مبكرة، خروج 1).
الاختبارات: `python3 -m unittest test_device_layers_guard -v`

skill: verification_before_completion
