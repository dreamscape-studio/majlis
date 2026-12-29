# I-362 — knowledge_guard

أداة QA بمكتبة Python القياسية فقط، للقراءة فقط (لا حذف ولا نقل ولا شبكة)،
تفحص قائمة ملفات Knowledge المصدرة (اسم/حجم بالبايت) وتفشل مغلقة عند:

- اسم مكرر (`DUPLICATE_NAME`)
- ملف فوق 20 MiB ‏(20971520 بايت، `FILE_TOO_LARGE`) — عند الحد تمامًا يمر
- مجموع فوق 200 MiB ‏(209715200 بايت، `TOTAL_TOO_LARGE`) — عند الحد تمامًا يمر
- غياب ملف مطلوب (`MISSING_REQUIRED`): `STUDIO.md` و`TASK-LIST.md`
  و`IMPLEMENTATION-LANES.md`

عدد الملفات ليس حدًا. الإدخال JSON: قائمة `[{"name": ..., "size": ...}]`
أو `{"files": [...]}`، ويقبل `size_bytes` بديلًا عن `size`. أي إدخال مشوه
(قائمة فارغة، حجم سالب/كسري/منطقي، اسم فارغ) مرفوض.

## الأوامر والنتائج الدقيقة (2026-12-28)

```text
$ python3 -m unittest -v test_knowledge_guard
Ran 9 tests in 0.113s — OK

$ python3 knowledge_guard.py clean.json   # الملفات الثلاثة المطلوبة، مجموع 839089
{"file_count": 3, "total_bytes": 839089, "verdict": "PASS", "violations": []}  exit 0

$ python3 knowledge_guard.py bad.json     # STUDIO.md مكرر و20971521 بايت، ومطلوبان غائبان
verdict FAIL: FILE_TOO_LARGE + DUPLICATE_NAME + MISSING_REQUIRED x2            exit 1

$ echo '[]' | python3 knowledge_guard.py -
{"verdict": "ERROR", ...}                                                      exit 2
```

الخروج: 0 ناجح، 1 مخالفات، 2 إدخال سيئ (fail-closed). الحكم JSON على stdout
في حقل `verdict`، لا على كود الخروج وحده.

## NOT TESTED

جرد Knowledge إنتاجي حقيقي مربوط عند الدمج بيد Leader؛ أسماء تختلف بحالة
الأحرف فقط تُعامل أسماء مختلفة؛ حدّا MiB مقابل MB العشري قرار موثق هنا
(20971520/209715200 بايت) ويؤكده Leader عند الدمج إن أراد غيره.
