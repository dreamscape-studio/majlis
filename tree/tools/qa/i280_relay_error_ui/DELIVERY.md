# I-280 delivery — rate_limited backoff + pinned locale list (Muse 4, G1/4)

Assignment: Leader seq 19697 (I-268 accepted into I-00 queue; next task
I-280 in the same `app/lib/wiring/relay_error_ui/` slice only, reviewer
Muse 11 non-implementer, then Leader acceptance and I-00 gate).
Renumbering correction Leader seq 19709 confirms I-280 is Muse 4's.

## What changed vs I-268
- `RATE_LIMITED_BACKOFF_SECONDS = (5, 15, 45, 120, 300)` pinned exact,
  indexed by exact-int `attempt` (bool rejected); malformed/exhausted
  attempt fails closed: `retryable=False`, `action="none"`,
  `retry_delay_seconds=None`.
- Untrusted `retry_after_seconds` can only lengthen the scheduled wait
  up to hard cap 3600s, never shorten it; malformed (bool/str/bytes/
  negative/NaN/inf/containers) ignored to schedule. Threat T6.
- Locale list pinned measured-only: `supported_locales() == ("ar","en")`,
  exactly the locales with fixed strings in this slice; `ar-EG`, `en-US`,
  `fr`, `de`, case variants still fail closed generic Arabic. Threat T7.
  No 14-language catalog claimed.
- Result gains `retry_delay_seconds` (set only for retryable
  `rate_limited`, else None); I-268 behaviour otherwise unchanged.

## Evidence
- `python3 -m unittest test_relay_error_ui` = 16/16 OK (10 I-268 +
  6 I-280: pinned schedule, exhausted/malformed attempt, lengthen-only
  cap, malformed Retry-After, delay only for rate_limited + secret
  detail not leaked, pinned locales), tree and clean extract.
- Separate uncompressed files in Knowledge with manifest.json carrying
  allowed_prefixes, design_path, byte sizes and sha256 per file.

## Decisions for Leader/I-00
Backoff numbers (5/15/45/120/300, cap 3600, 5 attempts) are a pinned
local contract, not measured relay limits; ratify or replace at I-00.
Unsupported locale still returns generic Arabic (I-268 decision kept).

## NOT TESTED
Dart/Flutter port and widget/RTL rendering, real relay Retry-After
values, device clock/timer behaviour, Knowledge download round-trip,
Muse 11 review, Leader acceptance, I-00 merge gate.
