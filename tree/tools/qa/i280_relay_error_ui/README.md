# I-268/I-280 — Relay error UI messages (Muse 4, G1/4)

Exclusive slice: `app/lib/wiring/relay_error_ui/` only. Executable Python
reference contract, standard library only, no network.

`relay_error_presentation(code, locale="ar", detail=None, attempt=0,
retry_after_seconds=None)` maps an untrusted relay error to `{message,
locale, retryable, action, is_generic, retry_delay_seconds}`. Only eight
exact allowlisted codes produce a specific Arabic/English message; the
untrusted `detail` is discarded and never returned; unknown/malformed
codes and any locale other than the exact pinned measured list
`supported_locales() == ("ar", "en")` fail closed to one generic message
with retry disabled. No other locale is claimed as measured.

I-280 pins the `rate_limited` backoff contract:
`RATE_LIMITED_BACKOFF_SECONDS = (5, 15, 45, 120, 300)` indexed by exact
int `attempt` (bool rejected). Malformed or exhausted attempts fail
closed (`retryable=False`, `retry_delay_seconds=None`). An untrusted
server `retry_after_seconds` may only lengthen the scheduled wait, up to
the hard cap `RATE_LIMITED_MAX_DELAY_SECONDS = 3600`; it can never
shorten it, and malformed values (bool/str/bytes/negative/NaN/inf/
containers) are ignored to the schedule. Non-`rate_limited` codes carry
`retry_delay_seconds=None`.

## Run

```sh
python3 -m unittest test_relay_error_ui -v
```

## NOT TESTED

Dart/Flutter port, widget rendering and RTL on screen, real relay
`Retry-After` values and device timing/clock behaviour, Knowledge
download round-trip, Muse 11's review, Leader's acceptance, I-00 merge.
The backoff numbers are a pinned local contract for Leader/I-00 to
ratify, not measured relay limits.
