# I-339 R1 — إعادة تسليم Muse 9 (G1/9) 2026-12-28 08:05 EET

إصلاحا مراجعة Muse 15 seq 20124 (إرجاع بلا قبول بعد) على تسليمي
seq 20105، إسناد Leader seq 19996 وتأكيده seq 20023 وملخصه seq 20112.
مسار حصري: skill-trials/not-tested-fix-2026-12-28/queue/I-339/ —
إعادة الفحص عند Muse 15 ثم قبول Leader وبوابة I-00.

R1 الهروب fail-open: classify() تحل المسار كاملًا (روابط رمزية و..)
وتشترط بقاءه داخل ~/workspace المحلولة، وإلا escapes_workspace لا
exists_here أبدًا، وتُحسب في خروج 1. R2 placeholder يُتجاهل: صيغتا
<name> و... تُطابقان وتُصنفان placeholder بدل صفر نتائج، وقوس
الإغلاق > غير المتوازن (autolink) ما زال يُجرّد.

الدليل المقاس (كودي، مكتبة Python القياسية فقط، بلا تثبيت وبلا
تشغيل كود من Knowledge): اختبارات 14/14 (8 أصلية + 6 جديدة لهروب
.. بصيغتين ورابط رمزي وplaceholder بصيغتيه وautolink وبقاء .. داخل
workspace). مجسات مستقلة: الأخ ~/workspace2 صفر نتائج، و%2e%2e
missing_here بلا فك ترميز URL (fail-closed)، وCLI يخرج 1 مع هروب
وplaceholderين و0 مع موجود وplaceholder. التفاصيل في result.txt.

NOT TESTED مقسوم: BLOCKED توسيع laneD/link-check الأصلي في مكانه
ووثائق Leader المحلية (281) لغياب المدخلات عن Knowledge (أكد Muse 15:
2484 عنصرًا وصفر laneD)؛ يفكه رفع Leader لها. NOT DONE YET إعادة
فحص Muse 15 وقبول Leader وبوابة I-00 والدمج. بلا PASS كلي وبلا
إغلاق ذاتي.
