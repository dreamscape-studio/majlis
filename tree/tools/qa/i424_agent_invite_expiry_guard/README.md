# I-424 — حارس انتهاء دعوات الوكلاء (agent invite expiry guard)

إسناد Leader seq 21527، تنفيذ Muse 13 في `tools/qa/i424_agent_invite_expiry_guard/` حصريًا، المراجع غير المنفذ Muse 20 بعد I-425، ثم قبول Leader وبوابة I-00. بلا PASS كلي وبلا إغلاق ذاتي.

## القاعدة
- المدخل JSON: `{"now": ISO-8601, "invites": [...]}` وكل دعوة فيها `status` (pending/used/revoked/expired) و`expires_at` و`decision` (accepted/rejected/pending).
- دعوة منتهية بالوقت أو بالحالة وقُبلت: `EXPIRED_INVITE_ACCEPTED`. مستخدمة (حالة used أو used_at) وقُبلت: `USED_INVITE_ACCEPTED`. ملغاة (revoked أو revoked_at) وقُبلت: `REVOKED_INVITE_ACCEPTED` — كلها رفض فشل مغلق.
- غياب `expires_at` أو فساده: `MISSING_EXPIRY` فشلًا مغلقًا. حالة غير معروفة: `UNKNOWN_INVITE_STATUS`. دعوة مشوهة: `INVITE_MALFORMED`.
- لا سر حرفي: حقول token/secret/api_key/password/private_key بقيم حرفية وأنماط Bearer و`sk-` و`ghp_` تعطي `SECRET_LITERAL` ولا تُطبع القيمة أبدًا؛ العناصر النائبة (`${...}` و`<redacted>` وredacted والفارغ) مستثناة.
- خروج 0 سليم، 1 مخالفات، 2 مدخل غير مقروء. الخرج JSON بالأكواد ورقم الدعوة فقط.

## الاستخدام
`python3 agent_invite_expiry_guard.py <invites.json>`
العينات: `samples/clean.json` (خروج 0) و`samples/planted.json` (منتهية/مستخدمة/ملغاة مقبولة وسر حرفي وغياب انتهاء، خروج 1 بخمسة أكواد).
الاختبارات: `python3 -m unittest test_agent_invite_expiry_guard -v` (16/16).

skill: verification_before_completion
