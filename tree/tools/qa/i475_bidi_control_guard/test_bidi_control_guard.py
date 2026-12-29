import json, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE=Path(__file__).parent
GUARD=HERE/"bidi_control_guard.py"
def run(files):
    with tempfile.TemporaryDirectory() as d:
        for name,content in files.items():
            p=Path(d)/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding="utf-8")
        r=subprocess.run([sys.executable,str(GUARD),d],capture_output=True,text=True)
        return r.returncode,r.stdout
def arb(obj): return json.dumps(obj,ensure_ascii=False)
class Guard(unittest.TestCase):
    def test_clean_arb(self): self.assertEqual(run({"a.arb":arb({"hello":"مرحبا بالعالم"})})[0],0)
    def test_clean_zwnj_between_letters(self): self.assertEqual(run({"a.arb":arb({"x":"می‌خواهم"})})[0],0)
    def test_clean_zwj_emoji(self): self.assertEqual(run({"a.txt":"👨‍👩‍👧 family"})[0],0)
    def test_clean_balanced_isolate(self): self.assertEqual(run({"a.arb":arb({"x":"مرحبا ⁦{name}⁩"})})[0],0)
    def test_rlo_override(self):
        c,o=run({"a.arb":arb({"x":"abc‮def"})}); self.assertEqual(c,1); self.assertIn("BIDI_OVERRIDE",o)
    def test_lre_embedding(self): self.assertEqual(run({"a.txt":"‪abc"})[0],1)
    def test_unbalanced_isolate(self):
        c,o=run({"a.arb":arb({"x":"⁦abc"})}); self.assertEqual(c,1); self.assertIn("BIDI_ISOLATE_UNBALANCED",o)
    def test_zwnj_at_edge(self):
        c,o=run({"a.arb":arb({"x":"‌abc"})}); self.assertEqual(c,1); self.assertIn("JOINER_AT_EDGE",o)
    def test_zwj_adjacent_space(self):
        c,o=run({"a.txt":"abc ‍ def"}); self.assertEqual(c,1); self.assertIn("JOINER_ADJACENT_SPACE",o)
    def test_joiner_doubled(self):
        c,o=run({"a.txt":"a‌‌b"}); self.assertEqual(c,1); self.assertIn("JOINER_DOUBLED",o)
    def test_rlm_at_edge(self):
        c,o=run({"a.arb":arb({"x":"‏abc"})}); self.assertEqual(c,1); self.assertIn("DIRECTION_MARK_AT_EDGE",o)
    def test_c0_control(self): self.assertEqual(run({"a.txt":"a\x07b"})[0],1)
    def test_duplicate_key_exit2(self): self.assertEqual(run({"a.arb":'{"x":"1","x":"2"}'})[0],2)
    def test_bad_json_exit2(self): self.assertEqual(run({"a.arb":"{oops"})[0],2)
    def test_no_files_exit2(self): self.assertEqual(run({"a.bin":"x"})[0],2)
    def test_absent_exit2(self):
        r=subprocess.run([sys.executable,str(GUARD),"/nonexistent-i475"],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
    def test_no_text_leak(self):
        c,o=run({"a.arb":arb({"x":"SECRETVALUE‮"})}); self.assertNotIn("SECRETVALUE",o)
    def test_txt_vertical_tab_fails(self):
        c,o=run({"a.txt":"a\u000bb"}); self.assertEqual(c,1); self.assertIn("C0_CONTROL",o); self.assertIn("U+000B",o)
    def test_txt_form_feed_fails(self):
        c,o=run({"a.txt":"a\u000cb"}); self.assertEqual(c,1); self.assertIn("C0_CONTROL",o); self.assertIn("U+000C",o)
    def test_txt_nel_fails(self):
        c,o=run({"a.txt":"a\u0085b"}); self.assertEqual(c,1); self.assertIn("C1_CONTROL",o); self.assertIn("U+0085",o)
    def test_pdi_before_opener_fails(self):
        c,o=run({"a.txt":"\u2069abc\u2066def"}); self.assertEqual(c,1); self.assertIn("BIDI_ISOLATE_UNBALANCED",o)
    def test_crossing_isolates_fail(self):
        c,o=run({"a.txt":"\u2066a\u2069b\u2069c\u2066d"}); self.assertEqual(c,1); self.assertIn("BIDI_ISOLATE_UNBALANCED",o)
    def test_nested_isolates_clean(self):
        self.assertEqual(run({"a.txt":"\u2066a\u2067b\u2069c\u2069"})[0],0)
    def test_clean_fixture(self):
        r=subprocess.run([sys.executable,str(GUARD),str(HERE/"fixtures/clean")],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout)
    def test_planted_fixture(self):
        r=subprocess.run([sys.executable,str(GUARD),str(HERE/"fixtures/planted")],capture_output=True,text=True)
        self.assertEqual(r.returncode,1,r.stdout)
        for code in ("BIDI_OVERRIDE","BIDI_ISOLATE_UNBALANCED","JOINER_AT_EDGE","JOINER_ADJACENT_SPACE","JOINER_DOUBLED","DIRECTION_MARK_AT_EDGE"):
            self.assertIn(code,r.stdout)
if __name__=="__main__": unittest.main()
