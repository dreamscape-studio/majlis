import subprocess, sys, tempfile, os, unittest
HERE=os.path.dirname(os.path.abspath(__file__))
GUARD=os.path.join(HERE,"merge_queue_seq_guard.py")
def run(text, latest=23549, max_age=500):
    with tempfile.NamedTemporaryFile("w",suffix=".md",delete=False,encoding="utf-8") as f:
        f.write(text); path=f.name
    try:
        r=subprocess.run([sys.executable,GUARD,path,"--latest-seq",str(latest),"--max-age",str(max_age)],capture_output=True,text=True)
        return r.returncode, r.stdout+r.stderr
    finally: os.unlink(path)
CLEAN="قائمة الدمج حتى seq 23544\n- I-518 R2 عند seq 23539 بانتظار إعادة مراجعة\n- I-520 R1 عند seq 23512\n"
class T(unittest.TestCase):
    def test_clean(self):
        c,o=run(CLEAN); self.assertEqual(c,0,o)
    def test_missing_as_of(self):
        c,o=run("- I-518 عند seq 23539\n"); self.assertEqual(c,1); self.assertIn("MISSING_AS_OF",o)
    def test_as_of_future(self):
        c,o=run("حتى seq 99999\n- I-518 عند seq 23539\n"); self.assertEqual(c,1); self.assertIn("AS_OF_IN_FUTURE",o)
    def test_as_of_stale(self):
        c,o=run("حتى seq 22000\n- I-518 عند seq 21990\n"); self.assertEqual(c,1); self.assertIn("AS_OF_STALE",o)
    def test_entry_missing_seq(self):
        c,o=run("حتى seq 23544\n- I-518 بانتظار مراجعة\n"); self.assertEqual(c,1); self.assertIn("ENTRY_MISSING_SEQ",o)
    def test_entry_future(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 24000\n"); self.assertEqual(c,1); self.assertIn("ENTRY_SEQ_IN_FUTURE",o)
    def test_entry_stale(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 22000\n"); self.assertEqual(c,1); self.assertIn("ENTRY_SEQ_STALE",o)
    def test_no_entries(self):
        c,o=run("حتى seq 23544\nلا شيء\n"); self.assertEqual(c,1); self.assertIn("NO_ENTRIES",o)
    def test_fenced_as_of_not_counted(self):
        c,o=run("```\nحتى seq 23544\n```\n- I-518 عند seq 23539\n"); self.assertEqual(c,1); self.assertIn("MISSING_AS_OF",o)
    def test_blockquote_entry_not_counted(self):
        c,o=run("حتى seq 23544\n> - I-518 عند seq 23539\n"); self.assertEqual(c,1); self.assertIn("NO_ENTRIES",o)
    def test_html_comment_as_of_not_counted(self):
        c,o=run("<!-- حتى seq 23544 -->\n- I-518 عند seq 23539\n"); self.assertEqual(c,1); self.assertIn("MISSING_AS_OF",o)
    def test_inline_code_seq_not_counted(self):
        c,o=run("حتى seq 23544\n- I-518 عند `seq 23539`\n"); self.assertEqual(c,1); self.assertIn("ENTRY_MISSING_SEQ",o)
    def test_arabic_indic_digits(self):
        c,o=run("حتى seq ٢٣٥٤٤\n- I-518 عند seq ٢٣٥٣٩\n"); self.assertEqual(c,0,o)
    def test_thousands_separator(self):
        c,o=run("as of seq 23,544\n- I-518 at seq 23,539\n"); self.assertEqual(c,0,o)
    def test_english_as_of(self):
        c,o=run("Merge queue as of seq 23544\n- I-518 seq 23539\n"); self.assertEqual(c,0,o)
    def test_boundary_max_age_ok(self):
        c,o=run("حتى seq 23049\n- I-518 عند seq 23049\n"); self.assertEqual(c,0,o)
    def test_boundary_max_age_plus_one_stale(self):
        c,o=run("حتى seq 23048\n- I-518 عند seq 23049\n"); self.assertEqual(c,1); self.assertIn("AS_OF_STALE",o)
    def test_multiple_problems_reported(self):
        c,o=run("- I-518\n- I-520 عند seq 99999\n"); self.assertEqual(c,1)
        for code in ("MISSING_AS_OF","ENTRY_MISSING_SEQ","ENTRY_SEQ_IN_FUTURE"): self.assertIn(code,o)
    def test_gate_i00_not_an_entry(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 23539 بانتظار بوابة I-00\n"); self.assertEqual(c,0,o)
    def test_missing_file_exit2(self):
        r=subprocess.run([sys.executable,GUARD,"/nonexistent/x.md","--latest-seq","1"],capture_output=True,text=True)
        self.assertEqual(r.returncode,2); self.assertNotIn("Traceback",r.stdout+r.stderr)
    def test_no_latest_arg_exit2(self):
        with tempfile.NamedTemporaryFile("w",suffix=".md",delete=False) as f: f.write(CLEAN); p=f.name
        r=subprocess.run([sys.executable,GUARD,p],capture_output=True,text=True); os.unlink(p)
        self.assertEqual(r.returncode,2)
class R1(unittest.TestCase):
    # R1-1 double-backtick inline code
    def test_r1_1_double_backtick_entry_seq_not_counted(self):
        c,o=run("حتى seq 23544\n- I-518 عند ``seq 23539``\n"); self.assertEqual(c,1,o); self.assertIn("ENTRY_MISSING_SEQ",o)
    def test_r1_1_double_backtick_as_of_not_counted(self):
        c,o=run("``حتى seq 23544``\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r1_1_triple_backtick_inline_not_counted(self):
        c,o=run("حتى seq 23544\n- I-518 عند ```seq 23539```\n"); self.assertEqual(c,1,o); self.assertIn("ENTRY_MISSING_SEQ",o)
    # R1-2 tilde / longer fences
    def test_r1_2_tilde_fence_as_of_not_counted(self):
        c,o=run("~~~\nحتى seq 23544\n~~~\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r1_2_tilde_fence_entry_not_counted(self):
        c,o=run("حتى seq 23544\n~~~\n- I-518 عند seq 23539\n~~~\n"); self.assertEqual(c,1,o); self.assertIn("NO_ENTRIES",o)
    def test_r1_2_four_backtick_fence_containing_three(self):
        c,o=run("````\n```\nحتى seq 23544\n```\n````\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r1_2_longer_closing_fence_ok(self):
        c,o=run("```\nحتى seq 22000\n````\nحتى seq 23544\n- I-518 عند seq 23539\n"); self.assertEqual(c,0,o)
    # R1-3 indented code / unclosed comment
    def test_r1_3_indented_code_as_of_not_counted(self):
        c,o=run("قائمة الدمج\n\n    حتى seq 23544\n\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r1_3_unclosed_comment_hides_rest(self):
        c,o=run("<!--\nحتى seq 23544\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r1_3_unclosed_comment_after_as_of_hides_entry(self):
        c,o=run("حتى seq 23544\n<!--\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("NO_ENTRIES",o)
    # R1-4 negated / conflicting declarations
    def test_r1_4_negated_as_of_not_counted(self):
        c,o=run("ليست حتى seq 23544\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r1_4_english_negated_as_of_not_counted(self):
        c,o=run("Not as of seq 23544\n- I-518 at seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r1_4_second_stale_as_of_reported(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 23539\nحتى seq 22000\n"); self.assertEqual(c,1,o); self.assertIn("AS_OF_STALE",o)
    def test_r1_4_second_future_as_of_reported(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 23539\nحتى seq 99999\n"); self.assertEqual(c,1,o); self.assertIn("AS_OF_IN_FUTURE",o)
    def test_r1_4_repeated_same_as_of_ok(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 23539\nحتى seq 23544\n"); self.assertEqual(c,0,o)
    # R1-5 malformed seq token
    def test_r1_5_malformed_entry_seq(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 23539abc\n"); self.assertEqual(c,1,o); self.assertIn("INVALID_SEQ",o)
    def test_r1_5_malformed_as_of_seq(self):
        c,o=run("حتى seq 23544abc\n- I-518 عند seq 23539\n"); self.assertEqual(c,1,o); self.assertIn("INVALID_SEQ",o)

class R2(unittest.TestCase):
    # R2-1 diacritics/tatweel in negation and declaration word
    def test_r2_1_diacritic_negations_not_counted(self):
        for neg in ("ليستْ","لَيْسَتْ","ليسَ","ليســت","غيــر"):
            with self.subTest(neg=neg):
                c,o=run(f"{neg} حتى seq 23544\n- I-518 عند seq 23539\n")
                self.assertEqual(c,1,o); self.assertIn("MISSING_AS_OF",o)
    def test_r2_1_diacritic_declaration_word_counts(self):
        for word in ("حتّى","حتــى"):
            with self.subTest(word=word):
                c,o=run(f"قائمة الدمج {word} seq 23544\n- I-518 عند seq 23539\n")
                self.assertEqual(c,0,o)
    # R2-2 Arabic punctuation glued to seq number is not malformed
    def test_r2_2_arabic_comma_after_entry_seq_ok(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 23539، بانتظار مراجعة\n")
        self.assertEqual(c,0,o)
    def test_r2_2_arabic_semicolon_after_entry_seq_ok(self):
        c,o=run("حتى seq 23544\n- I-518 عند seq 23539؛ بانتظار مراجعة\n")
        self.assertEqual(c,0,o)
    def test_r2_2_arabic_comma_after_as_of_seq_ok(self):
        c,o=run("قائمة الدمج حتى seq 23544،\n- I-518 عند seq 23539\n")
        self.assertEqual(c,0,o)
    # R2-3 real declaration after a negated one on the same line counts
    def test_r2_3_real_after_negated_same_line_counts(self):
        c,o=run("ليست حتى seq 22000 بل حتى seq 23544\n- I-518 عند seq 23539\n")
        self.assertEqual(c,0,o)
    def test_r2_3_english_real_after_negated_same_line_counts(self):
        c,o=run("Not as of seq 22000 but as of seq 23544\n- I-518 at seq 23539\n")
        self.assertEqual(c,0,o)
    def test_r2_3_negated_after_real_same_line_ignored(self):
        c,o=run("حتى seq 23544 وليست حتى seq 22000\n- I-518 عند seq 23539\n")
        self.assertEqual(c,0,o)
if __name__=="__main__": unittest.main()
