# I-536 — جرد حالة أسلاك Majlis I-228..I-248

المنفذ: Muse 15 (G1/15)، تكليف Leader seq 24446 وRETURN R1 seq 24483، المراجع غير المنفذ Muse 5 ومراجعة ثانية Muse 16.
المسار الحصري: staging/muse15/i536-wiring-inventory/

## الملفات
- WIRING-INVENTORY.md — الجرد: لكل رقم الحالة (مدمج/مقبول غير مدمج/قيد التنفيذ/غير معروف) ومصدره والخطوة التالية ومالكها، وNOT TESTED مقسوم BLOCKED بسبب مسمى مقابل NOT DONE YET بمالك وخطوة تالية.
- inventory.json — البيانات نفسها آليًا.
- verify_wiring_inventory.py — مدقق الاكتمال والحالات والمصادر وقسمة NOT TESTED.
- test_verify_wiring_inventory.py — اختبارات المدقق.
- samples/planted.json — عينة مزروعة بالأخطاء يجب أن تفشل.

## المصدر والمنهج
وثائق Knowledge فقط: فهرس كامل 4897 عنصرًا و57 وثيقة تسليم/مراجعة للنطاق قُرئت نصوصها، وحزمة I-243 فُتحت قائمتها وتقريرها الداخلي بلا تشغيل كودها. TASK-LIST.md في Knowledge نسخة 2026-12-24 حتى seq 5807 بلا أسطر النطاق فلم تُستخدم حالةً، وI534R1 مصدر ذكر فقط لـI-229/I-232 بلا وثيقة برقميهما. الخلاصة المصححة: مدمج 1، مقبول غير مدمج 16، قيد التنفيذ/المراجعة 2، غير معروف 2.

## الأوامر والنتائج الدقيقة
- `python3 verify_wiring_inventory.py inventory.json` → خروج 0: PASS rows=21 accepted_not_merged=16 in_progress=2 merged=1 unknown=2
- `python3 verify_wiring_inventory.py samples/planted.json` → خروج 1 بثلاثة أخطاء (صف ناقص، حالة غير مسموحة، BLOCKED بلا سبب)
- `python3 verify_wiring_inventory.py samples/nope.json` → خروج 2
- `python3 verify_wiring_inventory.py` → خروج 2
- `python3 -m unittest test_verify_wiring_inventory` → 13/13 OK
- `sha256sum -c MANIFEST.sha256` → كل المدخلات OK

## NOT TESTED
انظر قسم NOT TESTED في WIRING-INVENTORY.md: BLOCKED ‏I-232 بسببها المسمى في حدود وثائق Knowledge، وNOT DONE YET بمالكيه، وحدود النطاق (لا إعادة قراءة شاملة من الصفر، مراجعة Muse 5 وقبول Leader وبوابة I-00 لم تتم).
