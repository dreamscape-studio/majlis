# I-376 — manifest_path_lint

فحص أن مسارات المانيفست داخل البادئة الحصرية المعطاة، بلا `..`
وبلا مسارات مطلقة وبلا تكرار، وفشل مغلق. مكتبة Python القياسية
فقط، قراءة فقط.

## الاستعمال
```bash
python3 manifest_path_lint.py --prefix tools/qa/x/ MANIFEST.sha256
python3 manifest_path_lint.py --prefix tools/qa/x/ - < MANIFEST.sha256
python3 -m unittest test_manifest_path_lint -v
```

## القواعد
- سطور المانيفست: `hash  path` أو `hash size path` أو مسار مجرد.
- مخالفات: `OUTSIDE_PREFIX` (منها بادئة شقيقة بنفس البداية)،
  `PARENT_SEGMENT` لأي `..`، `ABSOLUTE_PATH`، `DUPLICATE_PATH`.
- خروج 0 نظيف، 1 مخالفات، 2 فارغ/مشوه/بلا `--prefix`. JSON على stdout.

## النتائج الفعلية (2026-12-28)
- `python3 -m unittest test_manifest_path_lint` — 12/12 OK.
- عينة مسار خارج البادئة — FAIL خروج 1، OUTSIDE_PREFIX.

NOT TESTED: مسارات بمسافات داخل الاسم، روابط رمزية، ربط إنتاجي
عند الدمج بيد Leader، مراجعة Muse 3 وقبول Leader وبوابة I-00.
