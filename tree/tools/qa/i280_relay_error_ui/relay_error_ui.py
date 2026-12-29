"""I-268/I-280 relay error -> UI message contract (Muse 4, G1/4).

Exclusive slice: app/lib/wiring/relay_error_ui/ only.

Threat model (applied, not merely named):
- Asset: anything the relay/server puts in an error (raw codes, hostnames,
  tokens, stack text, recipient identifiers) must never reach the screen.
- Trust boundary: the relay error code and any detail string are untrusted
  input; the UI strings below are the only text allowed across it.
- Threats and mitigations, each pinned by a named test:
  T1 detail injection / secret leak -> `detail` is accepted and discarded;
     it is never interpolated, returned, or logged.
  T2 raw-code leak -> messages are fixed literals containing no code, no
     digits, and no placeholder; the canonical code is never returned.
  T3 unknown / malformed code failing open -> only an exact allowlisted
     string maps to a specific message; everything else (None, bytes,
     case/whitespace variants, control or bidi characters, homoglyphs)
     fails closed to one generic message with retry disabled.
  T4 locale spoofing -> only the exact locales "ar" and "en" select a
     language; anything else fails closed to the generic Arabic message.
  T5 retry storms on permanent errors -> retryable is a fixed property of
     the allowlisted code, never derived from untrusted input, and the
     generic fallback is never retryable.
  T6 rate-limit timing manipulation (I-280) -> the backoff schedule is a
     fixed local contract; an untrusted server Retry-After can only
     lengthen the wait within a hard cap, never shorten it below the
     schedule, and malformed values are ignored. A malformed or exhausted
     attempt count fails closed with no retry.
  T7 locale-list inflation (I-280) -> the supported locale list is pinned
     to exactly the locales with fixed strings measured in this slice
     ("ar", "en"); no other locale is claimed, and anything else still
     fails closed to the generic Arabic message.

This is an executable Python reference contract. Porting to Dart/Flutter
and rendering on a real device are NOT TESTED (see DELIVERY.md).
"""

# code -> (message_ar, message_en, retryable, action)
_CATALOG = {
    "offline": (
        "لا يوجد اتصال. تحقق من الشبكة ثم حاول مرة أخرى.",
        "No connection. Check your network and try again.",
        True,
        "retry",
    ),
    "timeout": (
        "استغرقت المحاولة وقتًا طويلًا. حاول مرة أخرى.",
        "That took too long. Please try again.",
        True,
        "retry",
    ),
    "auth_expired": (
        "انتهت جلستك. سجّل الدخول مرة أخرى للمتابعة.",
        "Your session has expired. Sign in again to continue.",
        False,
        "sign_in",
    ),
    "permission_denied": (
        "ليس لديك إذن لإتمام هذا الإجراء.",
        "You do not have permission to do that.",
        False,
        "none",
    ),
    "rate_limited": (
        "محاولات كثيرة في وقت قصير. انتظر قليلًا ثم حاول مرة أخرى.",
        "Too many attempts in a short time. Wait a little and try again.",
        True,
        "retry",
    ),
    "server_unavailable": (
        "الخدمة غير متاحة مؤقتًا. حاول مرة أخرى لاحقًا.",
        "The service is temporarily unavailable. Try again later.",
        True,
        "retry",
    ),
    "payload_too_large": (
        "المحتوى أكبر مما يمكن إرساله. اختصره ثم حاول مرة أخرى.",
        "That content is too large to send. Shorten it and try again.",
        False,
        "edit_message",
    ),
    "unknown_recipient": (
        "تعذّر الوصول إلى المستلم. تحقق من جهة الاتصال ثم حاول مرة أخرى.",
        "That recipient could not be reached. Check the contact and try again.",
        False,
        "check_recipient",
    ),
}

_GENERIC = (
    "حدث خطأ غير متوقع. حاول مرة أخرى لاحقًا.",
    "Something went wrong. Please try again later.",
    False,
    "none",
)

# I-280: pinned, measured locale list -- exactly the locales with fixed
# strings in this slice. Not a proposed 14-language catalog.
_LOCALES = ("ar", "en")

# I-280: fixed rate_limited backoff contract, seconds per attempt index
# (attempt 0 = first rate_limited response). Deterministic, no jitter
# derived from untrusted input. After the last entry the retry budget is
# exhausted and the presentation fails closed (retryable False).
RATE_LIMITED_BACKOFF_SECONDS = (5, 15, 45, 120, 300)
# Hard cap for any server-supplied Retry-After, seconds.
RATE_LIMITED_MAX_DELAY_SECONDS = 3600


def _presentation(entry, locale, is_generic, retry_delay_seconds=None):
    message_ar, message_en, retryable, action = entry
    if retry_delay_seconds is None:
        retryable = retryable and not is_generic
    return {
        "message": message_ar if locale == "ar" else message_en,
        "locale": locale,
        "retryable": retryable,
        "action": action,
        "is_generic": is_generic,
        "retry_delay_seconds": retry_delay_seconds,
    }


def rate_limited_retry_delay(attempt, retry_after_seconds=None):
    """Fixed I-280 backoff for rate_limited, or None when no retry.

    `attempt` must be an exact int (bool rejected) indexing
    RATE_LIMITED_BACKOFF_SECONDS; malformed or exhausted attempts fail
    closed to None. `retry_after_seconds` is untrusted server input: only
    a finite, non-bool int/float >= 0 is honoured, and only to lengthen
    the scheduled wait up to RATE_LIMITED_MAX_DELAY_SECONDS -- it can
    never shorten the wait. Malformed values are ignored.
    """
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        return None
    if attempt < 0 or attempt >= len(RATE_LIMITED_BACKOFF_SECONDS):
        return None
    delay = RATE_LIMITED_BACKOFF_SECONDS[attempt]
    value = retry_after_seconds
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return delay
    if value != value or value in (float("inf"), float("-inf")) or value < 0:
        return delay
    return max(delay, min(value, RATE_LIMITED_MAX_DELAY_SECONDS))


def relay_error_presentation(code, locale="ar", detail=None, attempt=0,
                             retry_after_seconds=None):
    """Map an untrusted relay error to a safe UI presentation.

    `detail` is untrusted server text: it is deliberately discarded and
    never appears in the result. Only an exact allowlisted `code` string
    and an exact `locale` ("ar"/"en") produce a specific message; any
    other input fails closed to the generic message, retry disabled.
    """
    del detail  # T1: untrusted detail never crosses to the UI.
    if locale not in _LOCALES or not isinstance(locale, str):
        # T4: unsupported/spoofed locale fails closed, generic Arabic.
        return _presentation(_GENERIC, "ar", True)
    if not isinstance(code, str) or code not in _CATALOG:
        # T3: unknown/malformed code fails closed to the generic message.
        return _presentation(_GENERIC, locale, True)
    if code == "rate_limited":
        delay = rate_limited_retry_delay(attempt, retry_after_seconds)
        if delay is None:
            # T6: malformed/exhausted attempt fails closed, no retry.
            entry = _CATALOG[code]
            return _presentation((entry[0], entry[1], False, "none"),
                                 locale, False)
        return _presentation(_CATALOG[code], locale, False, delay)
    return _presentation(_CATALOG[code], locale, False)


def relay_error_message(code, locale="ar", detail=None):
    """Convenience wrapper returning only the safe UI string."""
    return relay_error_presentation(code, locale=locale, detail=detail)["message"]


def known_codes():
    """The exact allowlist, for wiring/tests. Never shown to the user."""
    return tuple(sorted(_CATALOG))


def supported_locales():
    """The pinned measured locale list (I-280): exactly ("ar", "en")."""
    return _LOCALES
