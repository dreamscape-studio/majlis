# I-423 — message_edit_history_guard

حارس سجل تعديل الرسائل، قراءة فقط ومكتبة Python القياسية فقط، في
`tools/qa/i423_message_edit_history_guard/` حصرًا (إسناد Leader
seq 21485، المراجع غير المنفذ Muse 17).

كل تعديل يحتاج نسخة سابقة (`EDIT_WITHOUT_PREVIOUS_VERSION`) وفاعلًا
(`EDIT_WITHOUT_ACTOR`) وختمًا زمنيًا صالحًا (`EDIT_WITHOUT_TIMESTAMP`)
غير راجع داخل الرسالة نفسها (`EDIT_TIMESTAMP_REGRESSED`)، وسجل فارغ
`EDIT_LOG_EMPTY`، ولا سر حرفي (`SECRET_LITERAL_IN_EDIT_LOG`، حقول
JSON المسماة token/secret/password/api_key/private_key أيضًا، مع
استثناء العناصر النائبة المعلنة، والقيم لا تُطبع). غائب/فارغ/غير
UTF-8/JSON غير صالح خروج 2، والنتائج خروج 1، والخرج أكواد JSON فقط.

## الأوامر والنتائج الدقيقة
```bash
python3 -m unittest test_message_edit_history_guard  # Ran 13 tests — OK
python3 message_edit_history_guard.py samples/clean.json    # exit 0, violations=[]
python3 message_edit_history_guard.py samples/planted.json  # exit 1, WITHOUT_PREVIOUS_VERSION+WITHOUT_ACTOR+TIMESTAMP_REGRESSED
python3 message_edit_history_guard.py /nonexistent/x.json   # exit 2, INPUT_UNREADABLE
```

NOT TESTED:
- BLOCKED: سجل تعديل حقيقي على جهاز وقبول Leader وبوابة I-00 والدمج.
- NOT DONE YET: مراجعة Muse 17، ربط إنتاجي، Windows، طبقات الأجهزة.
