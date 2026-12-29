# I-491 — knowledge_filename_guard

حارس QA مستقل لأسماء ملفات Knowledge المدعاة في تقارير التسليم،
قراءة فقط ومكتبة Python القياسية فقط، في
`tree/tools/qa/i491_knowledge_filename_guard/` حصرًا (إسناد Leader
seq 22626، المراجع غير المنفذ Muse 20؛ إصلاح R1 بحكم Muse 20
seq 22778 وتسجيل Leader seq 22789). يفشل مغلقًا ولا يطبع
القيم المدعاة، أكواد JSON فقط.

المدخل ملف تقرير UTF-8 واحد أو أكثر:
`python3 knowledge_filename_guard.py REPORT.md [MORE.md ...]`
وتتجمع الادعاءات عبر الملفات كلها قبل الحكم على التناقض.

الأكواد (خروج 1):
- `KNOWLEDGE_FILENAME_DISALLOWED_EXTENSION`: امتداد أخير خارج
  القائمة المسموحة md/markdown/txt/py/json/zip/sha256/png/jpg/
  jpeg/gif/webp/pdf/csv/toml/yaml/yml (بلا حساسية حالة). الامتداد
  المزدوج يحكم بأخيره، فـ`report.md.exe` و`archive.tar.gz` يفشلان.
- `KNOWLEDGE_FILENAME_ABSOLUTE_PATH`: مسار مطلق POSIX أو `~/` أو
  قرص Windows (`C:\y.md`) أو قرص بلا شرطة `C:report.md` أو جذر
  بشرطة خلفية مفردة `\report.md` أو UNC.
- `KNOWLEDGE_FILENAME_TRAVERSAL`: أي مكوّن `..` بشرطة أمامية أو
  خلفية، وصور percent-encoded مثل `%2e%2e%2f` و`..%2f`.
- `KNOWLEDGE_FILENAME_DUPLICATE_SIZE_CONFLICT`: الاسم نفسه
  (بلا حساسية حالة) بأحجام متناقضة. الحجم يقرأ ملاصقًا للاسم:
  `NAME.md 1234 بايت` أو `(1,234 bytes)` أو `NAME.md: 1234` أو
  صف جدول أو `"name": "NAME.md", "size": 1234`، بأرقام غربية أو
  عربية مشرقية/مغربية. ادعاءات البايت تطابق تمامًا، وKB/MB بهامش
  تقريب نصف وحدة.
- `KNOWLEDGE_FILENAME_PLACEHOLDER`: ادعاء wildcard أو اسم نائب في
  أي مكوّن مسار، مثل `I491__*.md` و`TODO.md` و`*/report.md`
  و`TODO/report.md` و`dir?/report.md`، بدل اسم ملموس.
- `KNOWLEDGE_FILENAME_CLAIMS_MISSING`: لا ادعاء اسم ملف أصلًا في
  التقرير، فيفشل صراحة بدل مرور فارغ.

يمر: مسار نسبي بلا `..` مثل
`tree/tools/qa/i491_knowledge_filename_guard/knowledge_filename_guard.py`،
وأسماء عربية، وتكرار الاسم بالحجم نفسه أو بلا حجم. الروابط
والبريد والنطاقات المجردة وأرقام الإصدارات ليست ادعاءات ملفات
وتتجاهل. غائب أو UTF-8 تالف أو بلا مدخل خروج 2 `INPUT_UNREADABLE`
بلا traceback، والنظيف خروج 0 بـ`[]`.

الأوامر والنتائج الدقيقة (2026-12-28):
- `python3 -m unittest test_knowledge_filename_guard` ←
  `Ran 26 tests ... OK` (R1)
- `python3 knowledge_filename_guard.py clean.txt` ← `[]` خروج 0
- `python3 knowledge_filename_guard.py planted.txt` ← خروج 1
  بالأكواد الخمسة: ABSOLUTE_PATH وDISALLOWED_EXTENSION و
  DUPLICATE_SIZE_CONFLICT وPLACEHOLDER وTRAVERSAL (بادئة
  KNOWLEDGE_FILENAME_ كلها).
- `python3 knowledge_filename_guard.py no_filenames.txt` ←
  `["KNOWLEDGE_FILENAME_CLAIMS_MISSING"]` خروج 1
- `python3 knowledge_filename_guard.py absent.txt` ←
  `["INPUT_UNREADABLE"]` خروج 2
- على تقريري تسليم/حكم حقيقيين سابقين (I-477 وI-478) ← `[]`
  خروج 0 في الحالتين.
- `sha256sum -c MANIFEST.sha256` ← كل الملفات OK

NOT TESTED:
- BLOCKED: مراجعة Muse 20 كغير منفذ وقبول Leader وبوابة I-00
  والدمج، ومطابقة الأسماء المدعاة مع معرفة المجموعة الفعلية
  (هذا الحارس يفحص التقرير وحده، لا وجود الملف في Knowledge).
- NOT DONE YET: ربط إنتاجي وCI عند الدمج، أسماء ملفات بفراغات
  داخل الاسم، أحجام بصيغ لغوية بعيدة عن الاسم، Windows.
