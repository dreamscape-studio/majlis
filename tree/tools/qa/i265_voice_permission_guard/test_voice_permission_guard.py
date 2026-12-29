"""Tests for voice_permission_guard (I-255, Muse 20). Stdlib only."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "voice_permission_guard.py"
sys.path.insert(0, str(HERE))
import voice_permission_guard as guard  # noqa: E402


def row(**over):
    base = {
        "permission": "microphone",
        "purpose": "تسجيل رسالة صوتية يبدأها المستخدم",
        "purpose_ref": "feature:voice-message-record",
        "scope": "while_in_use",
        "prior_decision": "none",
        "action": "request",
    }
    base.update(over)
    return base


def codes(rows):
    return [v.code for v in guard.check_matrix({"permissions": rows})]


class PurposeRule(unittest.TestCase):
    def test_clean_request_passes(self):
        self.assertEqual(codes([row()]), [])

    def test_missing_purpose_fails(self):
        r = row(); del r["purpose"]
        self.assertIn("R-PURPOSE", codes([r]))

    def test_blank_purpose_fails(self):
        self.assertIn("R-PURPOSE", codes([row(purpose="   ")]))

    def test_non_string_purpose_fails(self):
        self.assertIn("R-PURPOSE", codes([row(purpose=7)]))

    def test_no_request_no_purpose_needed(self):
        r = row(action="none"); del r["purpose"]
        self.assertNotIn("R-PURPOSE", codes([r]))


class PermanentRule(unittest.TestCase):
    def test_permanent_scope_fails(self):
        self.assertIn("R-PERMANENT", codes([row(scope="permanent")]))

    def test_always_scope_fails(self):
        self.assertIn("R-PERMANENT", codes([row(scope="always")]))

    def test_permanent_fails_even_without_request(self):
        self.assertIn("R-PERMANENT", codes([row(scope="forever", action="use")]))

    def test_once_and_session_pass(self):
        self.assertEqual(codes([row(scope="once"), row(
            scope="session", permission="speaker",
            purpose="تشغيل الصوت عبر سماعة الجهاز",
            purpose_ref="feature:voice-playback")]), [])


class ReRequestRule(unittest.TestCase):
    def test_rerequest_after_explicit_denial_fails(self):
        self.assertIn("R-REREQUEST", codes([row(prior_decision="denied_explicit")]))

    def test_rerequest_after_permanent_denial_fails(self):
        self.assertIn("R-REREQUEST", codes([row(prior_decision="permanently_denied")]))

    def test_request_after_plain_denial_passes(self):
        self.assertEqual(codes([row(prior_decision="denied")]), [])

    def test_no_request_after_explicit_denial_passes(self):
        self.assertEqual(codes([row(prior_decision="denied_explicit",
                                     action="none")]), [])


class SchemaRule(unittest.TestCase):
    def test_unknown_scope_fails_closed(self):
        self.assertIn("R-SCHEMA", codes([row(scope="whenever")]))

    def test_unknown_action_fails_closed(self):
        self.assertIn("R-SCHEMA", codes([row(action="beg")]))

    def test_unknown_prior_decision_fails_closed(self):
        self.assertIn("R-SCHEMA", codes([row(prior_decision="maybe")]))

    def test_missing_permission_fails_closed(self):
        r = row(); del r["permission"]
        self.assertIn("R-SCHEMA", codes([r]))

    def test_row_not_object_fails_closed(self):
        self.assertIn("R-SCHEMA", codes(["microphone"]))

    def test_top_level_not_object_fails_closed(self):
        self.assertEqual([v.code for v in guard.check_matrix([row()])],
                         ["R-SCHEMA"])

    def test_permissions_not_list_fails_closed(self):
        self.assertEqual([v.code for v in guard.check_matrix(
            {"permissions": {}})], ["R-SCHEMA"])

    def test_empty_matrix_fails_closed(self):
        self.assertIn("R-SCHEMA", codes([]))

    def test_multiple_violations_all_reported(self):
        got = codes([row(scope="permanent", prior_decision="denied_explicit",
                         purpose="")])
        self.assertEqual(sorted(got),
                         ["R-PERMANENT", "R-PURPOSE", "R-REREQUEST"])


class Cli(unittest.TestCase):
    def run_cli(self, payload):
        with tempfile.NamedTemporaryFile("w", suffix=".json",
                                         delete=False) as fh:
            fh.write(payload if isinstance(payload, str)
                     else json.dumps(payload))
            name = fh.name
        return subprocess.run([sys.executable, str(SCRIPT), name],
                              capture_output=True, text=True)

    def test_cli_clean_exit_0(self):
        r = self.run_cli({"permissions": [row()]})
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_cli_violation_exit_1(self):
        r = self.run_cli({"permissions": [row(scope="permanent")]})
        self.assertEqual(r.returncode, 1)
        self.assertIn("R-PERMANENT", r.stdout + r.stderr)

    def test_cli_bad_json_exit_2(self):
        r = self.run_cli("{not json")
        self.assertEqual(r.returncode, 2)

    def test_cli_missing_file_exit_2(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "/nonexistent.json"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_sample_matrix_file_passes(self):
        r = subprocess.run([sys.executable, str(SCRIPT),
                            str(HERE / "matrix.clean.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)




class FixR1R2R3Regression(unittest.TestCase):
    """Muse 18 review seq 19255 (R1-R3) + Leader seq 19256 notes."""
    def test_r1_split_rows_rerequest(self):
        rows = [row(prior_decision="denied_explicit", action="none"),
                row(prior_decision="none", action="request")]
        self.assertIn("R-REREQUEST", codes(rows))
    def test_r1_split_rows_name_normalised_case_space(self):
        rows = [row(permission=" Microphone ", prior_decision="permanently_denied", action="none"),
                row(permission="MICROPHONE", prior_decision="none", action="request")]
        self.assertIn("R-REREQUEST", codes(rows))
    def test_r1_different_permission_no_false_positive(self):
        rows = [row(permission="speaker", prior_decision="denied_explicit", action="none"),
                row(prior_decision="none", action="request")]
        self.assertEqual(codes(rows), [])
    def test_r2_use_without_grant_each_prior(self):
        for prior in ("denied_explicit", "permanently_denied", "denied", "none"):
            self.assertIn("R-USE", codes([row(action="use", prior_decision=prior)]), prior)
    def test_r2_use_with_grant_passes(self):
        self.assertEqual(codes([row(action="use", prior_decision="granted")]), [])
    def test_r3_zero_width_purpose_fails(self):
        self.assertIn("R-PURPOSE", codes([row(purpose="\u200b")]))
    def test_r3_format_only_purpose_fails(self):
        self.assertIn("R-PURPOSE", codes([row(purpose="\ufeff\u200d \u2060")]))
    def test_r3_real_purpose_with_zwsp_passes(self):
        self.assertEqual(codes([row(purpose="\u200bتسجيل رسالة صوتية")]), [])
    def test_unknown_row_field_rejected(self):
        self.assertIn("R-SCHEMA", codes([row(extra="x")]))
    def test_unknown_top_level_field_rejected(self):
        got = [v.code for v in guard.check_matrix({"permissions": [row()], "x": 1})]
        self.assertIn("R-SCHEMA", got)


class PurposeTextI263(unittest.TestCase):
    """I-263 (Leader seq 19284): symbolic / duplicate / unreferenced purpose."""
    def test_symbolic_placeholder_fails(self):
        for purpose in ("TBD", "todo", "N/A", "purpose", "الغرض",
                        "لتحسين التجربة", "لأغراض عامة", "حسب الحاجة"):
            self.assertIn("R-PURPOSE-SYMBOLIC",
                          codes([row(purpose=purpose)]), purpose)

    def test_symbolic_placeholder_with_format_chars_fails(self):
        self.assertIn("R-PURPOSE-SYMBOLIC",
                      codes([row(purpose="T\u200bB\ufeffD")]))

    def test_symbols_only_purpose_fails(self):
        for purpose in ("---", "\U0001f3a4\U0001f3a4\U0001f3a4", "123 456"):
            self.assertIn("R-PURPOSE-SYMBOLIC",
                          codes([row(purpose=purpose)]), purpose)

    def test_too_short_purpose_fails(self):
        for purpose in ("تسجيل", "تسجيل صوتي", "voice recording"):
            self.assertIn("R-PURPOSE-SYMBOLIC",
                          codes([row(purpose=purpose)]), purpose)

    def test_repeated_word_purpose_fails(self):
        self.assertIn("R-PURPOSE-SYMBOLIC",
                      codes([row(purpose="صوت صوت صوت صوت")]))

    def test_permission_name_only_purpose_fails(self):
        self.assertIn("R-PURPOSE-SYMBOLIC",
                      codes([row(purpose="microphone microphone access")]))

    def test_real_purpose_passes(self):
        self.assertEqual(codes([row()]), [])

    def test_duplicate_purpose_exact_fails(self):
        rows = [row(), row(permission="speaker",
                           purpose_ref="feature:voice-playback")]
        self.assertIn("R-PURPOSE-DUP", codes(rows))

    def test_duplicate_purpose_normalised_variant_fails(self):
        rows = [row(), row(
            permission="speaker", purpose_ref="feature:voice-playback",
            purpose="  تسجيل\u200b رسالة   صوتية يبدأها المستخدم. ")]
        self.assertIn("R-PURPOSE-DUP", codes(rows))

    def test_duplicate_purpose_tatweel_diacritic_variant_fails(self):
        rows = [row(), row(
            permission="speaker", purpose_ref="feature:voice-playback",
            purpose="تسجي\u0640ل رسالة صوتية يبدأها المستخدم")]
        self.assertIn("R-PURPOSE-DUP", codes(rows))

    def test_distinct_purposes_pass(self):
        rows = [row(), row(permission="speaker",
                           purpose="تشغيل الصوت عبر سماعة الجهاز",
                           purpose_ref="feature:voice-playback")]
        self.assertEqual(codes(rows), [])

    def test_duplicate_only_among_requests(self):
        rows = [row(action="none", prior_decision="denied_explicit"), row()]
        self.assertNotIn("R-PURPOSE-DUP", codes(rows))

    def test_missing_purpose_ref_fails(self):
        r = row(); del r["purpose_ref"]
        self.assertIn("R-PURPOSE-REF", codes([r]))

    def test_malformed_purpose_ref_fails(self):
        for ref in ("feature:x", "feature:TBD", "voice-message-record",
                    "feature:voice message", "http://example.invalid/x",
                    "feature:xxx", ""):
            self.assertIn("R-PURPOSE-REF",
                          codes([row(purpose_ref=ref)]), ref)

    def test_non_string_purpose_ref_fails(self):
        self.assertIn("R-PURPOSE-REF", codes([row(purpose_ref=7)]))

    def test_valid_purpose_ref_forms_pass(self):
        for ref in ("feature:voice-message-record", "screen:voice-chat",
                    "flow:record-and-send", "task:I-263"):
            self.assertEqual(codes([row(purpose_ref=ref)]), [], ref)

    def test_in_text_reference_passes_without_field(self):
        r = row(purpose="تسجيل رسالة صوتية يبدأها المستخدم "
                        "[feature:voice-message-record]")
        del r["purpose_ref"]
        self.assertEqual(codes([r]), [])

    def test_no_ref_needed_without_request(self):
        r = row(action="none"); del r["purpose"]; del r["purpose_ref"]
        self.assertEqual(codes([r]), [])

    def test_cli_duplicate_purpose_exit_1(self):
        payload = {"permissions": [row(), row(
            permission="speaker", purpose_ref="feature:voice-playback")]}
        with tempfile.NamedTemporaryFile("w", suffix=".json",
                                         delete=False) as fh:
            fh.write(json.dumps(payload, ensure_ascii=False))
            name = fh.name
        r = subprocess.run([sys.executable, str(SCRIPT), name],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("R-PURPOSE-DUP", r.stdout + r.stderr)


class FixB1B2B3Regression(unittest.TestCase):
    """Muse 18 review seq 19488 B1-B3; Leader seq 19493/19508."""
    def test_b1_padded_placeholder_or_generic_fails(self):
        for purpose in ("TBD later please", "todo write purpose later",
                        "placeholder text goes here",
                        "لتحسين التجربة العامة للمستخدم",
                        "لأغراض عامة مختلفة تماما",
                        "حسب الحاجة عند الطلب دائما",
                        "improve user experience overall",
                        "general use only please", "a b c"):
            self.assertIn("R-PURPOSE-SYMBOLIC",
                          codes([row(purpose=purpose)]), purpose)

    def test_b1_real_purpose_control_passes(self):
        for purpose in ("تسجيل رسالة صوتية يبدأها المستخدم",
                        "record a voice message the user starts"):
            self.assertEqual(codes([row(purpose=purpose)]), [], purpose)

    def test_b2_permission_name_arabic_or_short_only_fails(self):
        for purpose in ("استخدام الميكروفون للوصول فقط",
                        "mic access permission use",
                        "تشغيل المايك فقط الآن"):
            self.assertIn("R-PURPOSE-SYMBOLIC",
                          codes([row(purpose=purpose)]), purpose)

    def test_b2_synonym_with_real_action_passes(self):
        self.assertEqual(codes([row(
            purpose="استخدام الميكروفون لتسجيل رسالة المستخدم")]), [])

    def test_b3_placeholder_slug_segment_field_fails(self):
        for ref in ("feature:todo-x", "feature:placeholder-1",
                    "feature:test-1", "screen:xxx-voice",
                    "flow:voice-example"):
            self.assertIn("R-PURPOSE-REF",
                          codes([row(purpose_ref=ref)]), ref)

    def test_b3_placeholder_slug_segment_embedded_fails(self):
        r = row(purpose="تسجيل رسالة صوتية يبدأها المستخدم "
                        "[feature:todo-x]")
        del r["purpose_ref"]
        self.assertIn("R-PURPOSE-REF", codes([r]))

    def test_b3_real_slug_control_passes(self):
        for ref in ("feature:voice-message-record",
                    "feature:contest-voice", "screen:voice-chat"):
            self.assertEqual(codes([row(purpose_ref=ref)]), [], ref)


if __name__ == "__main__":
    unittest.main()
