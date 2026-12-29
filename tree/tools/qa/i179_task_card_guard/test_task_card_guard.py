#!/usr/bin/env python3
"""Tests for task_card_guard (I-179).  Standard library only.

Run from this directory:
    python3 -m unittest test_task_card_guard -v
"""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

import task_card_guard as guard

CLEAN_AR = """# I-179 — حارس حقول بطاقة المهمة

- رقم المهمة: I-179
- المالك: Muse 16
- المراجع غير المنفذ: Muse 13
- نطاق الكتابة: tools/qa/i179_task_card_guard/ فقط
- التحقق: unittest من الشجرة ومن استخراج نظيف للـZIP
"""

CLEAN_EN = """# Task card

Task: I-42
Owner: Muse 16
Reviewer: Muse 13
Write scope: tools/qa/example/ only
Verification: run the unit tests and record the exact result
"""


def codes(text):
    return {(issue.field, issue.code) for issue in guard.check_text(text)}


def without(text, prefix):
    return "\n".join(
        line for line in text.splitlines() if not line.startswith(prefix)
    )


class CleanCardsTest(unittest.TestCase):
    def test_clean_arabic_list(self):
        self.assertEqual(guard.check_text(CLEAN_AR), [])

    def test_clean_english_plain_lines(self):
        self.assertEqual(guard.check_text(CLEAN_EN), [])

    def test_clean_markdown_table_arabic(self):
        text = (
            "| الحقل | القيمة |\n"
            "|---|---|\n"
            "| رقم المهمة | I-7 |\n"
            "| المالك | Muse 16 |\n"
            "| المراجع غير المنفذ | Muse 13 |\n"
            "| نطاق الكتابة | tools/qa/x/ |\n"
            "| التحقق | unittest |\n"
        )
        self.assertEqual(guard.check_text(text), [])

    def test_clean_markdown_table_english(self):
        text = (
            "| Field | Value |\n"
            "| --- | --- |\n"
            "| Task ID | I-8 |\n"
            "| Owner | Muse 16 |\n"
            "| Reviewer | Muse 13 |\n"
            "| Scope | tools/qa/x/ |\n"
            "| Verification | unittest |\n"
        )
        self.assertEqual(guard.check_text(text), [])

    def test_heading_supplies_task_id(self):
        text = without(CLEAN_AR, "- رقم المهمة")
        self.assertEqual(guard.check_text(text), [])

    def test_bold_labels(self):
        text = (
            "- **رقم المهمة:** I-9\n"
            "- **المالك:** Muse 16\n"
            "- **المراجع غير المنفذ:** Muse 13\n"
            "- **نطاق الكتابة:** tools/qa/x/\n"
            "- **التحقق:** unittest\n"
        )
        self.assertEqual(guard.check_text(text), [])

    def test_aliases_scope_and_verification_method(self):
        text = (
            "Task number: I-10\n"
            "Implementer: Muse 16\n"
            "Non-implementer reviewer: Muse 13\n"
            "Scope: tools/qa/x/\n"
            "طريقة التحقق: unittest\n"
        )
        self.assertEqual(guard.check_text(text), [])

    def test_implementer_alias_not_confused_with_reviewer_label(self):
        text = (
            "- رقم المهمة: I-11\n"
            "- المنفذ: Muse 16\n"
            "- المراجع غير المنفذ: Muse 13\n"
            "- نطاق الكتابة: tools/qa/x/\n"
            "- التحقق: unittest\n"
        )
        self.assertEqual(guard.check_text(text), [])

    def test_duplicate_same_value_is_clean(self):
        text = CLEAN_AR + "- المالك: Muse 16\n"
        self.assertEqual(guard.check_text(text), [])

    def test_bom_and_crlf(self):
        text = "\ufeff" + CLEAN_AR.replace("\n", "\r\n")
        self.assertEqual(guard.check_text(text), [])

    def test_fenced_code_examples_are_ignored(self):
        text = CLEAN_AR + "\n```\n- المالك: Someone Else\n```\n"
        self.assertEqual(guard.check_text(text), [])

    def test_extra_fields_are_ignored(self):
        text = CLEAN_AR + "- الاعتماديات: I-00\n- الملفات: README.md\n"
        self.assertEqual(guard.check_text(text), [])


class MissingEmptyPlaceholderTest(unittest.TestCase):
    def test_missing_task_id(self):
        text = without(without(CLEAN_AR, "- رقم المهمة"), "# I-179")
        self.assertIn(("task_id", "missing_field"), codes(text))

    def test_missing_owner(self):
        self.assertIn(
            ("owner", "missing_field"), codes(without(CLEAN_AR, "- المالك"))
        )

    def test_missing_reviewer(self):
        self.assertIn(
            ("reviewer", "missing_field"),
            codes(without(CLEAN_AR, "- المراجع")),
        )

    def test_missing_write_scope(self):
        self.assertIn(
            ("write_scope", "missing_field"),
            codes(without(CLEAN_AR, "- نطاق الكتابة")),
        )

    def test_missing_verification(self):
        self.assertIn(
            ("verification", "missing_field"),
            codes(without(CLEAN_AR, "- التحقق")),
        )

    def test_empty_owner_value(self):
        text = CLEAN_AR.replace("- المالك: Muse 16", "- المالك:")
        self.assertIn(("owner", "empty_value"), codes(text))

    def test_empty_table_value(self):
        text = (
            "| رقم المهمة | I-7 |\n"
            "| المالك |  |\n"
            "| المراجع | Muse 13 |\n"
            "| نطاق الكتابة | tools/qa/x/ |\n"
            "| التحقق | unittest |\n"
        )
        self.assertIn(("owner", "empty_value"), codes(text))

    def test_placeholder_todo_scope(self):
        text = CLEAN_AR.replace(
            "tools/qa/i179_task_card_guard/ فقط", "TODO"
        )
        self.assertIn(("write_scope", "placeholder_value"), codes(text))

    def test_placeholder_tbd_verification(self):
        text = CLEAN_EN.replace(
            "run the unit tests and record the exact result", "TBD"
        )
        self.assertIn(("verification", "placeholder_value"), codes(text))

    def test_placeholder_dash_reviewer(self):
        text = CLEAN_AR.replace("- المراجع غير المنفذ: Muse 13",
                                 "- المراجع غير المنفذ: —")
        self.assertIn(("reviewer", "placeholder_value"), codes(text))

    def test_placeholder_arabic_unspecified_owner(self):
        text = CLEAN_AR.replace("- المالك: Muse 16", "- المالك: غير محدد")
        self.assertIn(("owner", "placeholder_value"), codes(text))

    def test_placeholder_question_mark_task(self):
        text = without(CLEAN_AR, "# I-179").replace(
            "- رقم المهمة: I-179", "- رقم المهمة: ?"
        )
        self.assertIn(("task_id", "placeholder_value"), codes(text))

    def test_placeholder_bracketed(self):
        text = CLEAN_EN.replace("Owner: Muse 16", "Owner: [name]")
        self.assertIn(("owner", "placeholder_value"), codes(text))

    def test_placeholder_todo_with_note(self):
        text = CLEAN_EN.replace("Reviewer: Muse 13",
                                 "Reviewer: TODO assign later")
        self.assertIn(("reviewer", "placeholder_value"), codes(text))


class ConflictAndIdentityTest(unittest.TestCase):
    def test_conflicting_owner_values(self):
        text = CLEAN_AR + "- المالك: Muse 19\n"
        self.assertIn(("owner", "conflicting_values"), codes(text))

    def test_conflicting_scope_via_alias(self):
        text = CLEAN_EN + "Scope: somewhere/else/\n"
        self.assertIn(("write_scope", "conflicting_values"), codes(text))

    def test_reviewer_equals_owner(self):
        text = CLEAN_AR.replace("Muse 13", "Muse 16")
        self.assertIn(("reviewer", "reviewer_equals_owner"), codes(text))

    def test_reviewer_equals_owner_case_and_spacing(self):
        text = CLEAN_EN.replace("Reviewer: Muse 13",
                                 "Reviewer:   Muse   16 ")
        self.assertIn(("reviewer", "reviewer_equals_owner"), codes(text))

    def test_reviewer_contains_owner_word_boundary(self):
        text = CLEAN_AR.replace("- المراجع غير المنفذ: Muse 13",
                                 "- المراجع غير المنفذ: Muse 16 (غير منفذ)")
        self.assertIn(("reviewer", "reviewer_equals_owner"), codes(text))

    def test_similar_but_different_reviewer_is_clean(self):
        # Muse 1 is not Muse 16: no substring false positive.
        text = CLEAN_AR.replace("Muse 13", "Muse 1")
        self.assertEqual(guard.check_text(text), [])


class TaskIdFormatTest(unittest.TestCase):
    def _with_task(self, value):
        return without(CLEAN_AR, "# I-179").replace(
            "- رقم المهمة: I-179", f"- رقم المهمة: {value}"
        )

    def test_invalid_task_no_dash(self):
        self.assertIn(("task_id", "invalid_task_id"),
                      codes(self._with_task("I179")))

    def test_invalid_task_bare_number(self):
        self.assertIn(("task_id", "invalid_task_id"),
                      codes(self._with_task("179")))

    def test_invalid_task_letters(self):
        self.assertIn(("task_id", "invalid_task_id"),
                      codes(self._with_task("I-ABC")))

    def test_invalid_task_extra_text_after_id(self):
        self.assertIn(("task_id", "invalid_task_id"),
                      codes(self._with_task("I-179 حارس البطاقة")))

    def test_two_task_ids_in_field(self):
        self.assertIn(("task_id", "multiple_task_ids"),
                      codes(self._with_task("I-179 I-180")))

    def test_heading_and_field_task_ids_differ(self):
        text = CLEAN_AR.replace("- رقم المهمة: I-179",
                                 "- رقم المهمة: I-180")
        self.assertIn(("task_id", "multiple_task_ids"), codes(text))

    def test_malformed_heading_task_id(self):
        text = without(CLEAN_AR, "- رقم المهمة").replace(
            "# I-179", "# I179"
        )
        self.assertIn(("task_id", "invalid_task_id"), codes(text))


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def write(self, name, content, binary=False):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        mode = "wb" if binary else "w"
        kwargs = {} if binary else {"encoding": "utf-8"}
        with open(path, mode, **kwargs) as handle:
            handle.write(content)
        return path

    def run_cli(self, argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            result = guard.main(argv)
        return result, stdout.getvalue(), stderr.getvalue()

    def test_cli_clean_file_exit_0(self):
        path = self.write("clean.md", CLEAN_AR)
        result, out, _ = self.run_cli([path])
        self.assertEqual(result, 0)
        self.assertIn("OK ", out)
        self.assertIn("checked=1 clean=1 with_issues=0 input_errors=0", out)

    def test_cli_broken_file_exit_1(self):
        path = self.write("broken.md", without(CLEAN_AR, "- التحقق"))
        result, out, _ = self.run_cli([path])
        self.assertEqual(result, 1)
        self.assertIn("verification: missing_field", out)

    def test_cli_missing_path_exit_2(self):
        result, _, err = self.run_cli([os.path.join(self.dir, "nope.md")])
        self.assertEqual(result, 2)
        self.assertIn("not found", err)

    def test_cli_empty_file_exit_2(self):
        path = self.write("empty.md", "")
        result, _, err = self.run_cli([path])
        self.assertEqual(result, 2)
        self.assertIn("empty file", err)

    def test_cli_whitespace_only_file_exit_2(self):
        path = self.write("blank.txt", "  \n\n\t\n")
        result, _, _ = self.run_cli([path])
        self.assertEqual(result, 2)

    def test_cli_non_utf8_exit_2(self):
        path = self.write("bad.md", b"\xff\xfe\x00\x01", binary=True)
        result, _, err = self.run_cli([path])
        self.assertEqual(result, 2)
        self.assertIn("not valid UTF-8", err)

    def test_cli_empty_directory_exit_2_not_clean(self):
        empty = os.path.join(self.dir, "empty-dir")
        os.makedirs(empty)
        result, out, err = self.run_cli([empty])
        self.assertEqual(result, 2)
        self.assertIn("no .md/.txt files", err)
        self.assertNotIn("clean=1", out)

    def test_cli_directory_without_cards_exit_2(self):
        self.write("only.py", "print('hi')\n")
        result, _, _ = self.run_cli([self.dir])
        self.assertEqual(result, 2)

    def test_cli_directory_recursive_finds_nested_broken(self):
        self.write("a/clean.md", CLEAN_AR)
        self.write("a/b/broken.txt", without(CLEAN_AR, "- المالك"))
        result, out, _ = self.run_cli([os.path.join(self.dir, "a")])
        self.assertEqual(result, 1)
        self.assertIn("checked=2 clean=1 with_issues=1", out)

    def test_cli_multiple_files_one_broken_exit_1(self):
        clean = self.write("clean.md", CLEAN_AR)
        broken = self.write("broken.md", CLEAN_EN.replace("Muse 13",
                                                           "Muse 16"))
        result, out, _ = self.run_cli([clean, broken])
        self.assertEqual(result, 1)
        self.assertIn("reviewer: reviewer_equals_owner", out)

    def test_cli_input_error_beats_issues_exit_2(self):
        broken = self.write("broken.md", without(CLEAN_AR, "- التحقق"))
        result, _, _ = self.run_cli(
            [broken, os.path.join(self.dir, "missing.md")]
        )
        self.assertEqual(result, 2)

    def test_cli_no_arguments_exit_2(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                guard.main([])
        self.assertEqual(caught.exception.code, 2)

    def test_cli_output_does_not_leak_values(self):
        secret = "SECRET-VALUE-XYZ"
        path = self.write(
            "leak.md", CLEAN_AR + f"- المالك: {secret}\n"
        )
        result, out, err = self.run_cli([path])
        self.assertEqual(result, 1)
        self.assertNotIn(secret, out)
        self.assertNotIn(secret, err)
        self.assertIn("owner: conflicting_values", out)

    def test_cli_bom_crlf_file_exit_0(self):
        path = self.write(
            "bom.md",
            b"\xef\xbb\xbf" + CLEAN_AR.replace("\n", "\r\n").encode("utf-8"),
            binary=True,
        )
        result, _, _ = self.run_cli([path])
        self.assertEqual(result, 0)

    def test_cli_duplicate_path_checked_once(self):
        path = self.write("clean.md", CLEAN_AR)
        result, out, _ = self.run_cli([path, path])
        self.assertEqual(result, 0)
        self.assertIn("checked=1", out)


class PlaceholderDisguisesR1Test(unittest.TestCase):
    """R1 (Muse 13 review): clear placeholders in disguise must fail."""

    def test_owner_placeholder_disguises(self):
        disguises = [
            "(owner)", "{owner}", "(TBD)", "TBA", "to do", "pending",
            "to be assigned", "TODO!", "---", "?!", "N.A.", "… …",
            "غير محدد بعد", "لم يُحدد", "قيد التحديد", "سيُحدد لاحقًا",
            "T\u200bODO",
        ]
        for value in disguises:
            with self.subTest(value=value):
                text = CLEAN_AR.replace("- المالك: Muse 16",
                                        f"- المالك: {value}")
                self.assertIn(("owner", "placeholder_value"), codes(text))

    def test_scope_and_verification_placeholders(self):
        scope = CLEAN_AR.replace("tools/qa/i179_task_card_guard/ فقط",
                                 "(tools)")
        self.assertIn(("write_scope", "placeholder_value"), codes(scope))
        verification = CLEAN_AR.replace(
            "unittest من الشجرة ومن استخراج نظيف للـZIP", "TBA")
        self.assertIn(("verification", "placeholder_value"),
                      codes(verification))

    def test_placeholder_prefix_forms(self):
        for value in ["pending assignment", "unknown owner",
                      "unassigned yet", "to-be-assigned",
                      "(غير محدد)", "غير معروف بعد"]:
            with self.subTest(value=value):
                text = CLEAN_AR.replace("- المالك: Muse 16",
                                        f"- المالك: {value}")
                self.assertIn(("owner", "placeholder_value"), codes(text))

    def test_parenthesized_real_content_is_clean(self):
        text = CLEAN_AR.replace("- المالك: Muse 16",
                                "- المالك: (Muse 16, lead)")
        self.assertEqual(guard.check_text(text), [])
        scoped = CLEAN_AR.replace(
            "tools/qa/i179_task_card_guard/ فقط",
            "(tools/qa/i179_task_card_guard/ فقط)")
        self.assertEqual(guard.check_text(scoped), [])


class ReviewerIdentityR2Test(unittest.TestCase):
    """R2: reviewer == owner in alternate spellings must fail."""

    def test_reviewer_separator_and_format_variants(self):
        variants = ["Muse-16", "Muse_16", "Muse.16", "Muse16",
                    "Muse\u200b16", "\x1b[31mMuse 16"]
        for value in variants:
            with self.subTest(value=value):
                text = CLEAN_AR.replace("- المراجع غير المنفذ: Muse 13",
                                        f"- المراجع غير المنفذ: {value}")
                self.assertIn(("reviewer", "reviewer_equals_owner"),
                              codes(text))

    def test_short_owner_name_contained_in_reviewer(self):
        text = CLEAN_AR.replace("- المالك: Muse 16", "- المالك: Bo")
        text = text.replace("- المراجع غير المنفذ: Muse 13",
                            "- المراجع غير المنفذ: Bo (lead)")
        self.assertIn(("reviewer", "reviewer_equals_owner"), codes(text))

    def test_solid_identity_forms_still_fail(self):
        variants = ["muse 16", "Muse\t16", "Muse\u00a016",
                    "**Muse 16**", "(Muse 16)", "Muse 16.",
                    "Muse 16 (غير منفذ)"]
        for value in variants:
            with self.subTest(value=value):
                text = CLEAN_AR.replace("- المراجع غير المنفذ: Muse 13",
                                        f"- المراجع غير المنفذ: {value}")
                self.assertIn(("reviewer", "reviewer_equals_owner"),
                              codes(text))

    def test_similar_but_different_reviewers_are_clean(self):
        for value in ["Muse 1", "Muse 160", "Muse 13"]:
            with self.subTest(value=value):
                text = CLEAN_AR.replace("- المراجع غير المنفذ: Muse 13",
                                        f"- المراجع غير المنفذ: {value}")
                self.assertEqual(guard.check_text(text), [])


FIELDS_ONLY = (
    "- رقم المهمة: I-179\n"
    "- المالك: Muse 16\n"
    "- المراجع غير المنفذ: Muse 13\n"
    "- نطاق الكتابة: tools/qa/x/ فقط\n"
    "- التحقق: unittest\n"
)
ALL_MISSING = {(field, "missing_field") for field in guard.FIELDS}


class HiddenFieldsR3Test(unittest.TestCase):
    """R3: hidden/quoted fields never supply the card's fields."""

    def test_fields_in_html_comment_do_not_count(self):
        text = "<!--\n" + FIELDS_ONLY + "-->\n"
        self.assertEqual(codes(text), ALL_MISSING)

    def test_fields_in_indented_code_do_not_count(self):
        text = "".join("    " + line + "\n"
                       for line in FIELDS_ONLY.splitlines())
        self.assertEqual(codes(text), ALL_MISSING)

    def test_fields_in_tab_indented_code_do_not_count(self):
        text = "".join("\t" + line + "\n"
                       for line in FIELDS_ONLY.splitlines())
        self.assertEqual(codes(text), ALL_MISSING)

    def test_four_backtick_fence_quoting_three(self):
        text = "````\n```\n" + FIELDS_ONLY + "```\n````\n"
        self.assertEqual(codes(text), ALL_MISSING)

    def test_four_tilde_fence_quoting_three(self):
        text = "~~~~\n~~~\n" + FIELDS_ONLY + "~~~\n~~~~\n"
        self.assertEqual(codes(text), ALL_MISSING)

    def test_two_space_nested_list_is_clean(self):
        text = "\n".join("  " + line
                         for line in FIELDS_ONLY.splitlines()) + "\n"
        self.assertEqual(guard.check_text(text), [])

    def test_inline_comment_does_not_hide_real_fields(self):
        text = CLEAN_AR + "<!-- - المالك: Someone Else -->\n"
        self.assertEqual(guard.check_text(text), [])

    def test_unterminated_comment_hides_the_rest(self):
        text = CLEAN_AR.split("- المالك")[0] + "<!--\n- المالك: Muse 16\n"
        self.assertIn(("owner", "missing_field"), codes(text))


class SafePathOutputR4Test(unittest.TestCase):
    """R4: crafted file names cannot inject ANSI or forged lines."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def run_cli(self, argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            result = guard.main(argv)
        return result, stdout.getvalue(), stderr.getvalue()

    def test_broken_file_with_ansi_and_newline_in_name(self):
        path = os.path.join(self.dir, "bad\x1b[31m\nOK forged-clean.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(without(CLEAN_AR, "- التحقق"))
        result, out, _ = self.run_cli([path])
        self.assertEqual(result, 1)
        self.assertNotIn("\x1b", out)
        self.assertIn("\\x1b", out)
        self.assertIn("\\n", out)
        self.assertFalse(
            any(line.startswith("OK forged") for line in out.splitlines())
        )

    def test_missing_path_with_ansi_and_newline(self):
        path = os.path.join(self.dir, "gone\x1b[31m\nOK forged-clean.md")
        result, _, err = self.run_cli([path])
        self.assertEqual(result, 2)
        self.assertNotIn("\x1b", err)
        self.assertFalse(
            any(line.startswith("OK forged") for line in err.splitlines())
        )

    def test_cr_tab_and_zero_width_in_name_are_escaped(self):
        path = os.path.join(self.dir, "bad\r\t\u200bname.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(without(CLEAN_AR, "- التحقق"))
        result, out, _ = self.run_cli([path])
        self.assertEqual(result, 1)
        self.assertNotIn("\r", out)
        self.assertNotIn("\t", out)
        self.assertNotIn("\u200b", out)
        self.assertIn("\\r", out)
        self.assertIn("\\t", out)


class TaskIdAsciiDigitsR5Test(unittest.TestCase):
    """R5: non-ASCII digits are not a valid task id."""

    def test_non_ascii_digit_task_ids_are_invalid(self):
        for value in ["I-١٧٩", "I-１７９"]:
            with self.subTest(value=value):
                text = without(CLEAN_AR, "# I-179").replace(
                    "- رقم المهمة: I-179", f"- رقم المهمة: {value}")
                self.assertIn(("task_id", "invalid_task_id"), codes(text))

    def test_non_ascii_digit_id_beside_ascii_id_is_not_clean(self):
        for value in ["I-١٧٩", "I-１７９"]:
            with self.subTest(value=value):
                text = CLEAN_AR + f"- رقم المهمة: {value}\n"
                self.assertNotEqual(guard.check_text(text), [])
                self.assertIn(("task_id", "invalid_task_id"), codes(text))

    def test_non_ascii_digit_id_in_heading_is_not_clean(self):
        for value in ["I-١٧٩", "I-１７９"]:
            with self.subTest(value=value):
                text = without(CLEAN_AR, "- رقم المهمة").replace(
                    "# I-179", f"# {value}")
                self.assertNotEqual(guard.check_text(text), [])


class NonRegularFileR6Test(unittest.TestCase):
    """R6: a FIFO is an input error (exit 2), never a hang."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name
        here = os.path.dirname(os.path.abspath(__file__))
        self.guard_py = os.path.join(here, "task_card_guard.py")

    def run_guard(self, *paths):
        return subprocess.run(
            [sys.executable, self.guard_py, *paths],
            capture_output=True, text=True, timeout=10,
        )

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs os.mkfifo")
    def test_fifo_in_directory_exit_2_no_hang(self):
        fifo_dir = os.path.join(self.dir, "fifodir")
        os.makedirs(fifo_dir)
        os.mkfifo(os.path.join(fifo_dir, "card.md"))
        result = self.run_guard(fifo_dir)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a regular file", result.stderr)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs os.mkfifo")
    def test_fifo_named_explicitly_exit_2_no_hang(self):
        fifo = os.path.join(self.dir, "card.md")
        os.mkfifo(fifo)
        result = self.run_guard(fifo)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a regular file", result.stderr)

    def test_directory_with_only_symlink_to_directory_exit_2(self):
        target = os.path.join(self.dir, "target")
        os.makedirs(target)
        with open(os.path.join(target, "card.md"), "w",
                  encoding="utf-8") as handle:
            handle.write(CLEAN_AR)
        link_dir = os.path.join(self.dir, "linkonly")
        os.makedirs(link_dir)
        os.symlink(target, os.path.join(link_dir, "linked"))
        result = self.run_guard(link_dir)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("clean=1", result.stdout)


class PlaceholderSplitFullwidthB1Test(unittest.TestCase):
    """B1 (Muse 13 recheck seq 18210): split-letter, zero-width-
    separator and fullwidth placeholder owners must fail."""

    def assert_owner_placeholder(self, value):
        text = CLEAN_AR.replace("- المالك: Muse 16",
                                f"- المالك: {value}")
        self.assertIn(("owner", "placeholder_value"), codes(text))

    def test_split_letter_placeholders(self):
        for value in ["T.B.D.", "T-B-D", "T_B_D", "T/B/D",
                      "T O D O", "p e n d i n g"]:
            with self.subTest(value=value):
                self.assert_owner_placeholder(value)

    def test_zero_width_separator_arabic_placeholders(self):
        # غير + ZWSP / ZWNJ / WJ / SHY + محدد, لم+ZWSP+يحدد,
        # قيد+ZWSP+التحديد: zero-width is a separator, not a joiner
        # that hides the phrase.
        for value in ["غير\u200bمحدد", "غير\u200cمحدد",
                      "غير\u2060محدد", "غير\u00adمحدد",
                      "لم\u200bيحدد", "قيد\u200bالتحديد"]:
            with self.subTest(value=value):
                self.assert_owner_placeholder(value)

    def test_zero_width_separator_english_placeholder(self):
        self.assert_owner_placeholder("to\u200bbe\u200bassigned")

    def test_fullwidth_placeholders(self):
        # NFKC folds fullwidth letters before comparison.
        for value in ["ＴＯＤＯ", "ＴＢＤ", "ｔｏｄｏ",
                      "ｐｅｎｄｉｎｇ", "(ＴＢＤ)"]:
            with self.subTest(value=value):
                self.assert_owner_placeholder(value)

    def test_split_placeholder_with_note(self):
        for value in ["T.B.D. later", "p e n d i n g assignment"]:
            with self.subTest(value=value):
                self.assert_owner_placeholder(value)

    def test_parenthesized_real_content_still_clean(self):
        text = CLEAN_AR.replace("- المالك: Muse 16",
                                "- المالك: (Muse 16, lead)")
        self.assertEqual(guard.check_text(text), [])


class ReviewerIdentityUnicodeB2Test(unittest.TestCase):
    """B2 (Muse 13 recheck seq 18210): reviewer == owner in
    fullwidth / Arabic-Indic digit forms must fail."""

    def test_reviewer_unicode_variants_equal_owner(self):
        # Fullwidth digits, fullwidth name, fullwidth name+digits
        # (NFKC), and Arabic-Indic digits (explicit digit folding;
        # NFKC alone does not fold them).
        for value in ["Muse １６", "Ｍｕｓｅ 16",
                      "ＭＵＳＥ１６", "Muse ١٦"]:
            with self.subTest(value=value):
                text = CLEAN_AR.replace(
                    "- المراجع غير المنفذ: Muse 13",
                    f"- المراجع غير المنفذ: {value}")
                self.assertIn(("reviewer", "reviewer_equals_owner"),
                              codes(text))

    def test_similar_unicode_reviewers_still_clean(self):
        # Digit folding must not collapse distinct numbers.
        for value in ["Muse 1", "Muse 160", "Muse １",
                      "Muse １６０", "Muse ١", "Muse ١٦٠"]:
            with self.subTest(value=value):
                text = CLEAN_AR.replace(
                    "- المراجع غير المنفذ: Muse 13",
                    f"- المراجع غير المنفذ: {value}")
                self.assertEqual(guard.check_text(text), [])

    def test_duplicate_owner_unicode_variant_not_conflict(self):
        for value in ["Muse １６", "Muse ١٦"]:
            with self.subTest(value=value):
                text = CLEAN_AR + f"- المالك: {value}\n"
                self.assertEqual(guard.check_text(text), [])


class ExamplesTest(unittest.TestCase):
    def test_shipped_examples(self):
        here = os.path.dirname(os.path.abspath(__file__))
        clean = os.path.join(here, "examples", "clean-task-card.md")
        broken = os.path.join(here, "examples", "broken-task-card.md")
        clean_issues, clean_error = guard.check_file(clean)
        self.assertIsNone(clean_error)
        self.assertEqual(clean_issues, [])
        broken_issues, broken_error = guard.check_file(broken)
        self.assertIsNone(broken_error)
        self.assertEqual(
            {(i.field, i.code) for i in broken_issues},
            {
                ("task_id", "multiple_task_ids"),
                ("reviewer", "reviewer_equals_owner"),
                ("write_scope", "placeholder_value"),
                ("verification", "missing_field"),
            },
        )


if __name__ == "__main__":
    unittest.main()
