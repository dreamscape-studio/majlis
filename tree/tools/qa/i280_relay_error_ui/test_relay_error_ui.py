"""I-268 tests: every threat in the model is killed by a named test."""
import unicodedata
import unittest

from relay_error_ui import (known_codes, rate_limited_retry_delay,
                            relay_error_message, relay_error_presentation,
                            supported_locales)

SECRET = "token=PLANTED-SECRET host=relay.internal stack=Traceback"


class RelayErrorUiTests(unittest.TestCase):
    def test_known_codes_have_distinct_ar_and_en_messages(self):
        for locale in ("ar", "en"):
            messages = [relay_error_message(c, locale) for c in known_codes()]
            self.assertEqual(len(messages), len(set(messages)), locale)
            self.assertTrue(all(m.strip() for m in messages), locale)

    def test_t1_detail_never_leaks(self):
        for code in list(known_codes()) + ["nope", None]:
            for locale in ("ar", "en"):
                result = relay_error_presentation(code, locale, detail=SECRET)
                self.assertNotIn("PLANTED-SECRET", repr(result))
                self.assertNotIn("relay.internal", repr(result))
                self.assertNotIn("Traceback", repr(result))

    def test_t2_no_raw_code_digits_or_placeholders_in_messages(self):
        for code in known_codes():
            for locale in ("ar", "en"):
                message = relay_error_message(code, locale)
                self.assertNotIn(code, message)
                self.assertFalse(any(ch.isdigit() for ch in message), message)
                for marker in ("{}", "%s", "{", "}", "$"):
                    self.assertNotIn(marker, message)

    def test_t2_no_control_or_bidi_characters_in_messages(self):
        for code in list(known_codes()) + ["unknown"]:
            for locale in ("ar", "en"):
                for ch in relay_error_message(code, locale):
                    self.assertNotEqual(unicodedata.category(ch), "Cc")
                    self.assertNotIn(ord(ch), (0x202A, 0x202B, 0x202C, 0x202D,
                                                0x202E, 0x2066, 0x2067, 0x2068,
                                                0x2069, 0x200E, 0x200F))

    def test_t3_unknown_and_malformed_codes_fail_closed_generic(self):
        generic_ar = relay_error_message("definitely-unknown", "ar")
        malformed = [None, 404, 4.5, b"offline", True, "", " ", "OFFLINE",
                     " offline", "offline ", "offline\n", "offl\u200bine",
                     "\u202eoffline", "offlin\u0435", ["offline"],
                     {"code": "offline"}, "error_500", "relay/timeout"]
        for code in malformed:
            result = relay_error_presentation(code, "ar", detail=SECRET)
            self.assertTrue(result["is_generic"], repr(code))
            self.assertEqual(result["message"], generic_ar, repr(code))
            self.assertFalse(result["retryable"], repr(code))
            self.assertEqual(result["action"], "none", repr(code))

    def test_t3_generic_is_same_in_both_locales_regardless_of_code(self):
        self.assertEqual(relay_error_message("x", "en"),
                         relay_error_message(None, "en"))
        self.assertNotEqual(relay_error_message("x", "en"),
                            relay_error_message("x", "ar"))

    def test_t4_spoofed_locale_fails_closed_generic_arabic(self):
        generic_ar = relay_error_message("unknown", "ar")
        for locale in ("AR", "ar-EG", "en-US", "", None, 1, b"ar", " ar"):
            result = relay_error_presentation("offline", locale)
            self.assertTrue(result["is_generic"], repr(locale))
            self.assertEqual(result["locale"], "ar", repr(locale))
            self.assertEqual(result["message"], generic_ar, repr(locale))
            self.assertFalse(result["retryable"], repr(locale))

    def test_t5_retryable_is_fixed_per_code_and_never_for_generic(self):
        expected = {"offline": True, "timeout": True, "rate_limited": True,
                    "server_unavailable": True, "auth_expired": False,
                    "permission_denied": False, "payload_too_large": False,
                    "unknown_recipient": False}
        self.assertEqual(set(expected), set(known_codes()))
        for code, retryable in expected.items():
            self.assertEqual(
                relay_error_presentation(code, "en")["retryable"], retryable, code)
        self.assertFalse(relay_error_presentation("???", "en")["retryable"])

    def test_actions_are_from_fixed_allowlist(self):
        allowed = {"retry", "sign_in", "none", "edit_message", "check_recipient"}
        for code in list(known_codes()) + ["unknown", None]:
            self.assertIn(relay_error_presentation(code, "ar")["action"], allowed)

    def test_result_never_returns_the_code_itself(self):
        for code in known_codes():
            result = relay_error_presentation(code, "en")
            self.assertNotIn(code, repr(result.values()))



class I280BackoffAndLocaleTests(unittest.TestCase):
    def test_schedule_is_pinned_exact(self):
        from relay_error_ui import RATE_LIMITED_BACKOFF_SECONDS
        self.assertEqual(RATE_LIMITED_BACKOFF_SECONDS, (5, 15, 45, 120, 300))
        delays = [rate_limited_retry_delay(i) for i in range(5)]
        self.assertEqual(delays, [5, 15, 45, 120, 300])
        self.assertEqual(delays, sorted(delays))

    def test_exhausted_or_malformed_attempt_fails_closed(self):
        for attempt in (5, 6, 10**9, -1, None, True, False, 0.0, "0",
                        b"0", [0], {"attempt": 0}):
            self.assertIsNone(rate_limited_retry_delay(attempt), repr(attempt))
            result = relay_error_presentation("rate_limited", "en",
                                              attempt=attempt)
            self.assertFalse(result["retryable"], repr(attempt))
            self.assertIsNone(result["retry_delay_seconds"], repr(attempt))
            self.assertEqual(result["action"], "none", repr(attempt))

    def test_retry_after_can_only_lengthen_within_cap(self):
        self.assertEqual(rate_limited_retry_delay(0, 0), 5)
        self.assertEqual(rate_limited_retry_delay(0, 1), 5)
        self.assertEqual(rate_limited_retry_delay(0, 60), 60)
        self.assertEqual(rate_limited_retry_delay(4, 10**9), 3600)
        self.assertEqual(rate_limited_retry_delay(2, 45.5), 45.5)

    def test_malformed_retry_after_ignored_to_schedule(self):
        for value in (None, True, "60", b"60", -1, float("nan"),
                      float("inf"), float("-inf"), [60], {"s": 60}):
            self.assertEqual(rate_limited_retry_delay(1, value), 15,
                             repr(value))

    def test_presentation_carries_delay_only_for_rate_limited(self):
        result = relay_error_presentation("rate_limited", "ar", attempt=2,
                                          retry_after_seconds=99999,
                                          detail=SECRET)
        self.assertTrue(result["retryable"])
        self.assertEqual(result["retry_delay_seconds"], 3600)
        self.assertNotIn("PLANTED-SECRET", repr(result))
        for code in ("offline", "timeout", "auth_expired", "unknown"):
            other = relay_error_presentation(code, "en", attempt=0,
                                             retry_after_seconds=60)
            self.assertIsNone(other["retry_delay_seconds"], code)

    def test_supported_locales_pinned_measured_only(self):
        self.assertEqual(supported_locales(), ("ar", "en"))
        for locale in ("ar-EG", "en-US", "fr", "de", "AR", "EN"):
            result = relay_error_presentation("rate_limited", locale)
            self.assertTrue(result["is_generic"], locale)
            self.assertFalse(result["retryable"], locale)
            self.assertIsNone(result["retry_delay_seconds"], locale)


if __name__ == "__main__":
    unittest.main()
