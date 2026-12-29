# I-371 — blocker_id_dup_lint

أداة QA بمكتبة Python القياسية فقط، للقراءة فقط، تفحص سجل العوائق
وتفشل مغلقة عند:

- غياب معرف العائق أو فراغه أو كونه غير نص (`MISSING_ID` مع `index`)
- تكرار المعرف (`DUPLICATE_ID` مع كل `indexes` و`count`) — المقارنة
  بعد قص المسافات الطرفية وحساسة لحالة الأحرف

الإدخال JSON: قائمة `[{"id": ...}]` أو `{"blockers": [...]}`. أي إدخال
مشوه (قائمة فارغة، JSON مكسور، عنصر غير كائن، مستوى أعلى قياسي)
مرفوض خروج 2.

## الأوامر والنتائج الدقيقة (2026-12-28)

```text
$ python3 -m unittest -v test_blocker_id_dup_lint
Ran 12 tests — OK

$ echo '[{"id":"B-1"},{"id":"B-2"}]' | python3 blocker_id_dup_lint.py -
{"blocker_count": 2, "unique_id_count": 2, "verdict": "PASS", "violations": []}  exit 0

$ echo '[{"id":"B-1"},{"owner":"Leader"},{"id":" B-1 "}]' | python3 blocker_id_dup_lint.py -
verdict FAIL: MISSING_ID index 1 + DUPLICATE_ID B-1 indexes [0,2]   exit 1

$ echo '[]' | python3 blocker_id_dup_lint.py -
{"verdict": "ERROR", ...}                                          exit 2
```

الخروج: 0 ناجح، 1 مخالفات، 2 إدخال سيئ (fail-closed). الحكم JSON على
stdout في حقل `verdict`.

## NOT TESTED

سجل عوائق إنتاجي حقيقي مربوط عند الدمج بيد Leader؛ توحيد حالة الأحرف
أو الصيغ المكافئة Unicode للمعرفات (المقارنة حرفية بعد القص).
