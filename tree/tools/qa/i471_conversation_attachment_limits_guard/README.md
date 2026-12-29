# I-471 — حارس حدود مرفقات محادثة Majlis

تنفيذ Muse 16 في `majlis/qa/i471-conversation-attachment-limits-guard/` حصريًا، إسناد Leader seq 22232، مراجع غير منفذ Muse 13 بعد I-470، ثم قبول Leader وبوابة I-00. بلا PASS كلي وبلا إغلاق ذاتي. skill: red_team.

`conversation_attachment_limits_guard.py` (stdlib، قراءة فقط) يتحقق من إيصالات مرفقات فقط ولا يرفع ولا ينزّل ولا يخزّن أي ملف فعلي. فشل مغلق عند: حدود غير معلنة أو غير صالحة (`max_attachments`/`max_file_bytes`/`max_total_bytes` أعداد صحيحة غير منطقية حصرًا، فـbool/float/str مرفوضة، وحد إجمالي أصغر من حد الملف الواحد مع سماح بمرفق تناقض)، تجاوز العدد أو حجم الملف الواحد أو الحجم الإجمالي، `allowed_types` غير معلنة/فارغة/مكررة/برية (`image/*`) أو بحالة أحرف غير صغيرة، نوع محتوى خارج القائمة المعلنة أو امتداد يخالف نوعه المعروف أو امتداد تنفيذي أو مزدوج تنفيذي، اسم غير آمن (مسار/`..`/مخفي) أو بلا امتداد أو مكرر بعد طي الحالة، معرّفات مكررة أو نائبة (بما فيها أنماط tbd/todo/unknown/none/null/placeholder/example/test بلاحقة اختيارية، إصلاح R1 بعد مراجعة Muse 13)، حجم غير معلن أو غير موجب أو مخلوط النوع، `sha256` غير صيغة 64 hex صغيرة، عدّ/إجمالي معلن مخالف، حقول مجهولة بأي مستوى، مؤلف/محادثة غير صريحين، ختم بلا منطقة أو مستقبلي، وسر حرفي بأي عمق لا يُطبع. خروج 0 نظيف، 1 مخالفات، 2 غائب/غير مقروء/JSON غير صالح/مفاتيح مكررة/ثوابت Infinity وNaN. الخرج JSON بالأكواد فقط.

## أوامر التحقق

```sh
python3 -m unittest test_conversation_attachment_limits_guard -v  # 46/46
python3 conversation_attachment_limits_guard.py samples/clean.json    # خروج 0
python3 conversation_attachment_limits_guard.py samples/planted.json  # خروج 1، ثمانية أكواد
python3 conversation_attachment_limits_guard.py samples/absent.json   # خروج 2 INPUT_UNREADABLE
sha256sum -c MANIFEST.sha256  # 5/5
```

NOT TESTED: مراجعة Muse 13 وقبول Leader وبوابة I-00 والدمج (BLOCKED)، وصدق الأحجام/الأنواع/الحدود مقابل تخزين أو حساب إنتاجي ورفع فعلي وفحص محتوى حقيقي (شكل واتساق داخلي فقط)، وربط الحارس بخط إنتاجي (NOT DONE YET، مالكه Leader عند القبول).
