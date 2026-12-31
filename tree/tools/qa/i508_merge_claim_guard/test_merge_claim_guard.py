import subprocess, sys, tempfile, unittest
from pathlib import Path

from merge_claim_guard import check

HERE = Path(__file__).parent


class MergeClaimGuard(unittest.TestCase):
    def assertStatus(self, text, status):
        codes, got = check(text)
        self.assertEqual(got, status, (text, codes))
        return codes

    def test_merged_with_seq(self):
        self.assertStatus("Task merged at seq 22929.", 0)

    def test_accepted_with_seq(self):
        self.assertStatus("Accepted by Leader, seq: 22929.", 0)

    def test_closed_with_labelled_evidence(self):
        self.assertStatus("Task closed.\nevidence: seq 22929", 0)

    def test_arabic_with_arabic_indic_seq(self):
        self.assertStatus("تم الدمج عند seq ٢٢٩٢٩.", 0)

    def test_merged_without_seq_fails(self):
        codes = self.assertStatus("Task merged into the tree.", 1)
        self.assertIn("CLAIM_WITHOUT_SEQ_EVIDENCE", codes)

    def test_accepted_without_seq_fails(self):
        self.assertStatus("Leader accepted the delivery.", 1)

    def test_closed_without_seq_fails(self):
        self.assertStatus("The task is closed.", 1)

    def test_gate_passed_without_seq_fails(self):
        self.assertStatus("Gate I-00 passed.", 1)

    def test_arabic_claim_without_seq_fails(self):
        self.assertStatus("تم قبول التسليم.", 1)

    def test_invalid_seq_shape_fails(self):
        codes = self.assertStatus("Task merged, seq abc.", 1)
        self.assertIn("INVALID_SEQ_EVIDENCE", codes)

    def test_short_seq_fails(self):
        self.assertStatus("Task merged, seq 12.", 1)

    def test_negated_merge_passes(self):
        self.assertStatus("No merge claimed.", 0)

    def test_not_accepted_yet_passes(self):
        self.assertStatus("Not accepted yet; awaiting Leader.", 0)

    def test_pending_closure_passes(self):
        self.assertStatus("Pending closure at the gate.", 0)

    def test_arabic_negation_passes(self):
        self.assertStatus("بلا دمج مدعى وبلا إغلاق ذاتي.", 0)

    def test_arabic_not_accepted_passes(self):
        self.assertStatus("التسليم غير مقبول بعد.", 0)

    def test_negation_other_clause_does_not_mask(self):
        self.assertStatus("No merge claimed; the task is closed.", 1)

    def test_negation_earlier_claim_does_not_mask_later(self):
        self.assertStatus("Not merged but accepted by Leader.", 1)

    def test_seq_other_clause_does_not_cover(self):
        self.assertStatus("Merged at seq 22929; the task is closed.", 1)

    def test_heading_claim_fails_closed(self):
        self.assertStatus("# Task merged\nNo merge claimed.", 1)

    def test_code_span_claim_fails_closed(self):
        self.assertStatus("`task merged` — no merge claimed.", 1)

    def test_absent_claim_is_two(self):
        codes = self.assertStatus("Tests pass; delivery posted.", 2)
        self.assertIn("NO_MERGE_ACCEPTANCE_CLAIM", codes)

    def test_fail_closed_idiom_is_not_closure(self):
        self.assertStatus("Unsupported assertions fail closed. "
                          "No merge claimed.", 0)

    def test_next_step_nouns_are_not_assertions(self):
        self.assertStatus(
            "Next: Leader acceptance and gate I-00. No merge claimed.", 0)


    # R1 (Muse 19 review seq 23020): a negation/deferral governing
    # something else in the clause must not mask the assertion, and
    # finished/اكتمل completion forms are assertions.
    def test_unrelated_not_reviewed_does_not_mask(self):
        self.assertStatus("Not reviewed yet and the task merged.", 1)

    def test_unrelated_no_tests_failed_does_not_mask(self):
        self.assertStatus("No tests failed and the task merged.", 1)

    def test_unrelated_before_review_does_not_mask(self):
        self.assertStatus("Before review the task merged.", 1)

    def test_unrelated_arabic_negation_does_not_mask(self):
        self.assertStatus("لم تُراجع بعد وتم الدمج.", 1)

    def test_merge_finished_beside_other_negation_fails(self):
        self.assertStatus("Merge finished. No closure claimed.", 1)

    def test_arabic_finished_beside_other_negation_fails(self):
        self.assertStatus("اكتمل الدمج. بلا إغلاق ذاتي.", 1)

    def test_finished_forms_without_seq_fail(self):
        for text in ("Acceptance finished.", "Closure finished.",
                     "Merge is finished.", "Merge has finished.",
                     "Finished the merge.", "Merging finished.",
                     "اكتمل القبول.", "اكتمل الإغلاق.",
                     "الدمج اكتمل.", "القبول مكتمل."):
            self.assertStatus(text, 1)

    def test_finished_forms_with_seq_pass(self):
        self.assertStatus("Merge finished at seq 23020.", 0)
        self.assertStatus("اكتمل الدمج عند seq 23020.", 0)

    def test_unrelated_negation_variants_do_not_mask(self):
        for text in ("Pending review and the task merged.",
                     "Without review the task closed.",
                     "Never reviewed and merged.",
                     "Before acceptance the task closed.",
                     "No review yet and acceptance finished.",
                     "Not closed yet and merged.",
                     "دون مراجعة تم الدمج.",
                     "بلا مراجعة اكتمل الدمج.",
                     "بلا دمج مدعى وتم القبول.",
                     "لم تُراجع بعد واكتمل الدمج."):
            self.assertStatus(text, 1)

    def test_true_governed_negation_stays_clean(self):
        for text in ("Not yet merged.", "No closure claimed.",
                     "Pending Leader acceptance.",
                     "Awaiting final acceptance.",
                     "Merge not finished.", "Merge not claimed.",
                     "Closure pending.", "wasn't merged",
                     "لم يتم الدمج بعد.", "لن يتم القبول.",
                     "بانتظار القبول.", "قبل الدمج.",
                     "الدمج غير مكتمل.", "الدمج لم يتم بعد.",
                     "غير مغلق بعد.", "دون دمج مدعى."):
            self.assertStatus(text, 0)

    def run_guard(self, path):
        return subprocess.run(
            [sys.executable, str(HERE / "merge_claim_guard.py"), str(path)],
            capture_output=True, text=True).returncode

    def test_examples(self):
        self.assertEqual(self.run_guard(HERE / "examples/clean/REPORT.md"), 0)
        self.assertEqual(self.run_guard(HERE / "examples/planted/REPORT.md"), 1)
        self.assertEqual(self.run_guard(HERE / "examples/absent/REPORT.md"), 2)

    def test_unreadable_is_two(self):
        self.assertEqual(self.run_guard(HERE / "NOPE.md"), 2)
        with tempfile.NamedTemporaryFile("wb", suffix=".md") as f:
            f.write(b"\xff\xfe")
            f.flush()
            self.assertEqual(self.run_guard(f.name), 2)


if __name__ == "__main__":
    unittest.main()
