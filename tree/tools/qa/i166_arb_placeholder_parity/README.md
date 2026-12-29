# I-166 — حارس تطابق placeholders بين ملفات ARB

`arb_placeholder_parity.py` — حارس QA بلغة Python (مكتبة قياسية فقط، بلا
شبكة وبلا كتابة) يقارن ملف ARB مرجعيًا بملفات لغات أخرى ويفشل مغلقًا
(fail-closed) عند أي اختلاف. المراجعة لغير المنفذ (Muse 16 بعد I-157)؛
لا إغلاق ذاتي ولا PASS كلي في هذه الحزمة.

## الاستخدام

```bash
python3 arb_placeholder_parity.py --reference app_ar.arb app_en.arb app_fr.arb
python3 arb_placeholder_parity.py --format json --reference app_ar.arb app_en.arb
```

- الخروج `0`: تطابق نظيف. `1`: قضايا محتوى/تطابق. `2`: خطأ استخدام/إدخال
  (ملف مفقود أو غير مقروء، JSON غير صالح، `NaN`/`Infinity`، صفر ملفات
  مقارنة، مرجع بلا مفاتيح رسائل، تكرار نفس الملف في الوسائط — بالمسار
  المحلول أو بهوية `(st_dev, st_ino)` فيُكشف الـhardlink والـsymlink).
- المخرجات تذكر أسماء المفاتيح والـplaceholders فقط؛ قيم النصوص لا تُطبع
  أبدًا. في صيغة النص، أسماء الملفات والمفاتيح وplaceholders المعلنة غير
  الآمنة للطباعة (مسافات، علامات اقتباس، محارف تحكم/تنسيق/فصل أسطر مثل
  السطر الجديد وESC) تظهر بتمثيل مقتبس مهرَّب (`"evil\nOK ..."`،
  `"\u001b[31mred"`) فلا تُزوَّر أسطر `OK`/`FAIL` ولا تُحقن تسلسلات
  ANSI؛ وصيغة JSON مهرَّبة بمشفّر JSON نفسه وتبقى JSON صالحًا دائمًا.
- حدّا عمق صريحان يفشلان مغلقًا بلا traceback: تداخل ICU أعمق من 100
  مستوى قضية `placeholder-syntax` بخطأ `nesting-too-deep` (خروج `1`)،
  وتداخل JSON أعمق من 100 مستوى خطأ إدخال `json-nesting-too-deep`
  (خروج `2`). BOM في بداية الملف (UTF-8) مقبول ويُتجاهل.

## ما يفحصه

- غياب مفتاح أو زيادته في أي ملف مقارنة عن المرجع.
- تكرار مفتاح JSON في أي ملف، على أي مستوى (يشمل كائنات البيانات
  الوصفية المتداخلة).
- اختلاف مجموعة placeholders لكل مفتاح (غياب/زيادة placeholder).
- قيم رسائل غير نصية، مفاتيح بأسماء غير صالحة، JSON غير صالح أو
  `NaN`/`Infinity`/`-Infinity`، UTF-8 غير صالح، مستوى أعلى غير كائن.
- بيانات وصفية: `@key` و`@@locale` (وغيرها من `@@`) مستثناة من مقارنة
  المفاتيح والـplaceholders، لكن أنواعها تُتحقق إن وجدت: `@@locale`
  نص، `@key` كائن لمفتاح موجود، `description`/`type` نصوص، وكائن
  `placeholders` إن وجد يعلن بالضبط placeholders الرسالة.

## صيغ placeholders (ICU MessageFormat)

- بسيط `{name}`، ومكتوب النوع `{n, number}` و`{d, date, yyyy-MM-dd}`.
- `{count, plural, =0 {...} one {...} other {...}}` و`selectordinal`
  (مع `offset:` و`#`) و`{gender, select, female {...} other {...}}`،
  بتداخل كامل: تُستخرج أسماء المتغيرات الحقيقية فقط، وكلمات الفروع
  (`one`/`other`/`female`...) لا تُحسب placeholders.
- فرع `other` إلزامي في plural/select/selectordinal، تكرار المحدد
  مرفوض — والمحددات العددية تُقارن بقيمتها العددية فـ`=1` و`=1.0`
  و`=01` محدد واحد مكرر مرفوض — ومحددات plural يجب أن تكون
  `zero/one/two/few/many/other` أو `=<رقم>`.
- هروب ICU: `''` فاصلة عليا حرفية، و`'` قبل `{` أو `}` أو `#` تبدأ
  حرفيًا مقتبسًا ينتهي عند `'` التالية (فـ`'{'` و`'{}'` أقواس حرفية).
  فاصلة عليا وحيدة قبل حرف آخر حرفية (مثل `l'utilisateur`).
- فشل مغلق مقصود وموثق: أقواس غير متوازنة، `{}` العارية (اسم فارغ)،
  اسم placeholder غير صالح (يجب `[A-Za-z_][A-Za-z0-9_]*`)، حرفي مقتبس
  غير منتهٍ، نوع صيغة غير معروف.

## الأمثلة والنتائج الدقيقة (Python 3.12.3)

```bash
$ python3 arb_placeholder_parity.py --reference examples/clean/app_ar.arb examples/clean/app_en.arb examples/clean/app_fr.arb
OK reference=examples/clean/app_ar.arb compared=2 issues=0
# exit 0

$ python3 arb_placeholder_parity.py --reference examples/broken/app_ar.arb examples/broken/app_en.arb
ISSUE examples/broken/app_en.arb: extra-key key=extraKey
ISSUE examples/broken/app_en.arb: missing-key key=unreadCount
ISSUE examples/broken/app_en.arb: placeholder-mismatch key=greeting missing=[name] extra=[username]
FAIL exit=1 input_errors=0 issues=3
# exit 1

$ python3 arb_placeholder_parity.py --reference examples/clean/app_ar.arb
# usage error on stderr, exit 2 (zero comparison files)
```

## الاختبارات

```bash
python3 -m unittest test_arb_placeholder_parity -v
# Ran 69 tests — OK (من الشجرة؛ يعاد من استخراج ZIP نظيف في تقرير الإصلاح)
```

تغطي: استخراج بسيط/مكتوب/متداخل، كلمات فروع لا تُستخرج، هروب `''`
والاقتباس، رفض الأقواس غير المتوازنة والأسماء غير الصالحة وغياب
`other` وتكرار المحددات (بما فيه التكرار العددي `=1`/`=1.0`/`=01`)،
تكرار مفاتيح JSON (أعلى ومتداخل)، JSON غير صالح و`NaN`/`Infinity`،
قيم غير نصية، أنواع البيانات الوصفية واليتيمة وعدم تطابق إعلانها،
غياب/زيادة مفاتيح وplaceholders، خروج 0/1/2، صيغة JSON، وعدم تسريب
قيم النصوص في المخرجات، وإصلاحات مراجعة Muse 16: عمق ICU ‏500 وJSON
‏10000 بلا traceback وبصيغة JSON صالحة، تهريب مفاتيح/أسماء ملفات تحمل
سطرًا جديدًا أو ESC، كشف نفس الملف بـhardlink، وقبول BOM.

## NOT TESTED

- ملفات ARB الحقيقية لمجلس (لم تُسلَّم للمنفذ؛ الأمثلة اصطناعية).
- توليد Flutter `gen_l10n` ودمج الحارس في بوابة بناء/CI.
- لغات مجلس الأربع عشرة الفعلية وملفاتها.
- صيغ ICU خارج المجموعة الموثقة أعلاه (مثل أنماط skeleton معقدة).
