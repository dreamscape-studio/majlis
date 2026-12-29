# I-368 — blocker_owner_lint

أداة QA بمكتبة Python القياسية فقط، للقراءة فقط، تفحص سجل العوائق
وتفشل مغلقة عند:

- غياب المالك أو فراغه (`MISSING_OWNER`)
- غياب تاريخ المراجعة (`MISSING_REVIEW_DATE`)
- تاريخ مراجعة قبل اليوم (`OVERDUE_REVIEW` مع `days_overdue`) —
  المستحق اليوم نفسه يمر

الإدخال JSON: قائمة `[{"id": ..., "owner": ..., "review_date": "YYYY-MM-DD"}]`
أو `{"blockers": [...]}`. أي إدخال مشوه (قائمة فارغة، تاريخ غير صالح
الصيغة أو القيمة، عنصر غير كائن) مرفوض. `--today YYYY-MM-DD` يثبت
«اليوم» لنتائج حتمية؛ بدونه تاريخ النظام.

## الأوامر والنتائج الدقيقة (2026-12-28)

```text
$ python3 -m unittest -v test_blocker_owner_lint
Ran 8 tests — OK

$ echo '[{"id":"B-1","owner":"Muse 15","review_date":"2027-01-05"},
         {"id":"B-2","owner":"Leader","review_date":"2026-12-28"}]' \
    | python3 blocker_owner_lint.py - --today 2026-12-28
{"blocker_count": 2, "today": "2026-12-28", "verdict": "PASS", "violations": []}  exit 0

$ echo '[{"id":"B-3","review_date":"2026-12-20"},
         {"id":"B-4","owner":"Muse 13"}]' \
    | python3 blocker_owner_lint.py - --today 2026-12-28
verdict FAIL: MISSING_OWNER + OVERDUE_REVIEW (8 days) + MISSING_REVIEW_DATE   exit 1

$ echo '[]' | python3 blocker_owner_lint.py - --today 2026-12-28
{"verdict": "ERROR", ...}                                                      exit 2
```

الخروج: 0 ناجح، 1 مخالفات، 2 إدخال سيئ (fail-closed). الحكم JSON على
stdout في حقل `verdict`.

## NOT TESTED

سجل عوائق إنتاجي حقيقي مربوط عند الدمج بيد Leader؛ صيغ تاريخ غير
ISO (مرفوضة خروج 2 لا مقبولة)؛ تكرار `id` بين العوائق لا يُفحص.
