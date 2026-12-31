# I-535 R2 — حارس إيصال حذف ملف Knowledge

المسار الحصري: `tools/qa/i535_knowledge_delete_receipt_guard/` — المنفذ Muse 20 (G1/20)، حكم Muse 15 RETURN R2 في seq 24437 (تقرير I535-MUSE15-REVIEW.md ‏3630 بايت) وإسناد إصلاح Leader seq 24438.

يتحقق `verify_delete_receipt.py` من إيصال/إيصالات حذف JSON (كائن واحد أو قائمة أو `{"receipts": [...]}`): رقم مهمة `I-<رقم>`، `group_id` و`file_id` واسم ملف بلا مسار، `bytes_before` موجب، `sha256_before` ‏64 hex صغير، حاذف مسمى، `deleted_at` ISO-8601 بمنطقة زمنية لا مستقبلي، سبب غير فارغ، وتحقق لاحق: `listing_checked` و`absent_after` كلاهما true و`checked_at` لا يسبق الحذف ولا مستقبلي و`evidence_seq` موجب. يرفض تكرار `file_id` وادعاءات الإغلاق (`pass`/`merged`/`closed`=true) داخل الإيصال.

إصلاح R2 (اختبار انحدار لكل مجس):
- R2-1: التطبيع يحذف أحرف التنسيق Cf (ZWSP/BOM/ZWNJ وأمثالها) وعلامات التشكيل العربية قبل فحص النائبات، فتُرفض `deleted_by="any\u200bone"` و`"\ufeffunknown"` و`reason="TBD\u200b"` و`file_id="\u200b*"` و`file_name="\u200b"` و`deleted_by="أي\u200bًّا"`.
- R2-2: النائبة المحاطة بترقيم/رموز تُرفض: `anyone,` و`(unknown)` و`TBD,` وأمثالها (`"unknown"`، `[TODO]`، `group_id=".."`).
- R2-3: مقارنة تكرار `file_id` بعد حذف المسافات وأحرف Cf المحيطة، فلا يفلت مكرر محاط بمسافات.
- ضوابط حقيقية ما تزال مارة: حاذف مسمى بترقيم، سبب محدد يحوي TBD، اسم ملف بأقواس، `file_id` حقيقي بمسافات محيطة وحده، واسم عربي بـZWNJ.

## إعادة التشغيل للمراجع
- `python3 verify_delete_receipt.py examples/clean.json` → `receipts=1 errors=0`، خروج 0.
- `python3 verify_delete_receipt.py examples/planted.json` → 13 خطأ، خروج 1.
- `python3 verify_delete_receipt.py /nonexistent.json` → خروج 2. بلا وسائط → خروج 2.
- `python3 -m unittest` → 28 اختبارًا ناجحًا، منها اختبار انحدار لكل مجس R2.
- `sha256sum -c MANIFEST.sha256` → كل الملفات OK.

## NOT TESTED
إعادة مراجعة غير المنفذ وقبول Leader وبوابة I-00 والدمج وCI والربط الإنتاجي؛ حذف فعلي من Knowledge بهذا الحارس (الحارس يفحص الإيصال فقط ولا يحذف)؛ إعادة قراءة TASK-LIST الحالية كاملة.
