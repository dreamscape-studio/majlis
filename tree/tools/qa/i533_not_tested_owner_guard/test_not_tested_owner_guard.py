import unittest

from not_tested_owner_guard import check_text


def kinds(text):
    return [kind for _, kind in check_text(text)]


class NotDoneYet(unittest.TestCase):
    def test_complete_english_passes(self):
        self.assertEqual(kinds(
            "NOT TESTED:\n- NOT DONE YET: CI wiring; "
            "owner: Leader; next: name a slice\n"), [])

    def test_complete_arabic_passes(self):
        self.assertEqual(kinds(
            "NOT TESTED:\n- لم يُنجز بعد: ربط CI؛ "
            "المسؤول: Leader؛ التالي: تسمية شريحة\n"), [])

    def test_missing_owner_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; next: name a slice\n"),
            ["not-done-missing-owner"])

    def test_missing_next_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; owner: Leader\n"),
            ["not-done-missing-next"])

    def test_missing_both_flags_both(self):
        self.assertEqual(kinds("- NOT DONE YET: CI wiring\n"),
                         ["not-done-missing-owner",
                          "not-done-missing-next"])

    def test_arabic_missing_owner_flags(self):
        self.assertEqual(kinds(
            "- غير منجز بعد: ربط CI؛ التالي: تسمية شريحة\n"),
            ["not-done-missing-owner"])

    def test_placeholder_owner_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; owner: TBD; "
            "next: name a slice\n"),
            ["not-done-missing-owner"])

    def test_placeholder_next_arabic_flags(self):
        self.assertEqual(kinds(
            "- لم يتم بعد: ربط CI؛ المسؤول: Leader؛ "
            "التالي: غير محدد\n"),
            ["not-done-missing-next"])

    def test_empty_owner_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; owner: ; "
            "next: name a slice\n"),
            ["not-done-missing-owner"])

    def test_owner_in_next_item_does_not_count(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; next: name a slice\n"
            "- NOT DONE YET: docs; owner: Leader; next: write\n"),
            ["not-done-missing-owner"])

    def test_owner_on_continuation_line_counts(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring;\n"
            "  owner: Leader; next: name a slice\n"), [])

    def test_owner_after_blank_line_does_not_count(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; next: name a slice\n"
            "\nowner: Leader\n"),
            ["not-done-missing-owner"])

    def test_next_before_owner_passes(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; next: name a slice; "
            "owner: Leader\n"), [])

    def test_bold_label_complete_passes(self):
        self.assertEqual(kinds(
            "- **NOT DONE YET:** CI wiring; owner: Leader; "
            "next: name a slice\n"), [])

    def test_lowercase_label_flags_when_incomplete(self):
        self.assertEqual(kinds("- not done yet: CI wiring\n"),
                         ["not-done-missing-owner",
                          "not-done-missing-next"])


class Blocked(unittest.TestCase):
    def test_named_reason_passes(self):
        self.assertEqual(kinds(
            "- BLOCKED: non-implementer review pending, "
            "since 2026-12-28; owner: Muse 11; "
            "next: review with evidence\n"), [])

    def test_named_reason_arabic_passes(self):
        self.assertEqual(kinds(
            "- محظور: بانتظار مراجعة غير المنفذ، منذ 2026-12-28؛ "
            "المسؤول: Muse 11؛ التالي: حكم بالدليل\n"), [])

    def test_no_reason_flags(self):
        self.assertEqual(kinds(
            "- BLOCKED: owner: Muse 11; next: review\n"),
            ["blocked-no-reason"])

    def test_empty_reason_flags(self):
        self.assertEqual(kinds(
            "- BLOCKED: ; owner: Muse 11; next: review\n"),
            ["blocked-no-reason"])

    def test_placeholder_reason_flags(self):
        self.assertEqual(kinds(
            "- BLOCKED: TBD; owner: Muse 11; next: review\n"),
            ["blocked-no-reason"])

    def test_since_alone_is_not_a_reason(self):
        self.assertEqual(kinds(
            "- BLOCKED: since 2026-12-28; owner: Muse 11; "
            "next: review\n"),
            ["blocked-no-reason"])

    def test_blocked_without_owner_next_but_reason_passes(self):
        # This guard's BLOCKED rule is the named reason only.
        self.assertEqual(kinds(
            "- BLOCKED: waiting on gate I-00\n"), [])


class PlaceholderR1(unittest.TestCase):
    # Regression probes from Muse 20 review RETURN R1 (seq 23908):
    # each placeholder value below used to exit 0, must flag now.
    def test_owner_nobody_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; owner: nobody; "
            "next: name a slice\n"),
            ["not-done-missing-owner"])

    def test_owner_to_be_determined_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; "
            "owner: to be determined; next: name a slice\n"),
            ["not-done-missing-owner"])

    def test_owner_no_owner_arabic_flags(self):
        self.assertEqual(kinds(
            "- لم يُنجز بعد: ربط CI؛ المسؤول: لا مالك له؛ "
            "التالي: تسمية شريحة\n"),
            ["not-done-missing-owner"])

    def test_owner_will_be_determined_later_arabic_flags(self):
        self.assertEqual(kinds(
            "- لم يُنجز بعد: ربط CI؛ "
            "المسؤول: سيتم تحديده فيما بعد؛ "
            "التالي: تسمية شريحة\n"),
            ["not-done-missing-owner"])

    def test_next_later_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; owner: Leader; "
            "next: later\n"),
            ["not-done-missing-next"])

    def test_next_will_decide_later_flags(self):
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; owner: Leader; "
            "next: will decide later\n"),
            ["not-done-missing-next"])

    def test_next_determined_later_arabic_flags(self):
        self.assertEqual(kinds(
            "- لم يُنجز بعد: ربط CI؛ المسؤول: Leader؛ "
            "التالي: يحدد فيما بعد\n"),
            ["not-done-missing-next"])

    def test_next_later_arabic_flags(self):
        self.assertEqual(kinds(
            "- لم يُنجز بعد: ربط CI؛ المسؤول: Leader؛ "
            "التالي: فيما بعد\n"),
            ["not-done-missing-next"])

    def test_blocked_reason_later_flags(self):
        self.assertEqual(kinds(
            "- BLOCKED: later; owner: Muse 20; next: review\n"),
            ["blocked-no-reason"])

    def test_blocked_reason_to_be_determined_flags(self):
        self.assertEqual(kinds(
            "- BLOCKED: to be determined; owner: Muse 20; "
            "next: review\n"),
            ["blocked-no-reason"])

    def test_real_values_containing_words_pass(self):
        # Full-value matching only: real owner/next/reason text
        # that merely contains a placeholder word still passes.
        self.assertEqual(kinds(
            "- NOT DONE YET: CI wiring; "
            "owner: later-shift lead; "
            "next: decide later after review\n"), [])
        self.assertEqual(kinds(
            "- لم يُنجز بعد: ربط CI؛ "
            "المسؤول: فريق فيما بعد للمراجعة؛ "
            "التالي: يحدد فيما بعد موعد المراجعة بالدليل\n"), [])
        self.assertEqual(kinds(
            "- BLOCKED: later gate I-00 pending, "
            "to be determined by Leader review; "
            "owner: Muse 20; next: review\n"), [])


class HiddenMentions(unittest.TestCase):
    def test_fenced_example_passes(self):
        self.assertEqual(kinds(
            "```\n- NOT DONE YET: example without owner\n"
            "- BLOCKED:\n```\n"), [])

    def test_four_backtick_fence_with_inner_fence_passes(self):
        self.assertEqual(kinds(
            "````\n```\n- NOT DONE YET: example\n```\n````\n"),
            [])

    def test_blockquote_passes(self):
        self.assertEqual(kinds(
            "> - NOT DONE YET: quoted example\n"
            "> - BLOCKED:\n"), [])

    def test_inline_code_mention_passes(self):
        self.assertEqual(kinds(
            "The `NOT DONE YET:` label needs an owner, and "
            "``BLOCKED:`` needs a reason.\n"), [])

    def test_indented_code_block_passes(self):
        self.assertEqual(kinds(
            "Example:\n\n    - NOT DONE YET: indented example\n"),
            [])

    def test_prose_mention_passes(self):
        self.assertEqual(kinds(
            "A NOT DONE YET item must name its owner; "
            "a BLOCKED item must name its reason.\n"), [])

    def test_claim_after_fence_still_flags(self):
        self.assertEqual(kinds(
            "```\n- NOT DONE YET: example\n```\n"
            "- NOT DONE YET: real item; next: do it\n"),
            ["not-done-missing-owner"])


if __name__ == "__main__":
    unittest.main()
