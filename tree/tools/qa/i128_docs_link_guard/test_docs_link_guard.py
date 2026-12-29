import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from docs_link_guard import scan, slug
class Guard(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def write(self,rel,text):
        p=self.root/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding="utf-8"); return p
    def codes(self): return [f.code for f in scan(self.root)]
    def test_clean_relative_and_anchor(self):
        self.write("docs/a.md","# عنوان رئيسي\n[go](b.md#قسم-أول) [self](#عنوان-رئيسي)\n")
        self.write("docs/b.md","# قسم أول\n")
        self.assertEqual(self.codes(),[])
    def test_missing_file(self):
        self.write("a.md","[x](nope.md)\n"); self.assertEqual(self.codes(),["MISSING_FILE"])
    def test_missing_anchor(self):
        self.write("a.md","[x](b.md#no)\n"); self.write("b.md","# Yes\n")
        self.assertEqual(self.codes(),["MISSING_ANCHOR"])
    def test_external_ignored(self):
        self.write("a.md","[x](https://example.invalid/x) [m](mailto:a@b.c) [p](//cdn.example/x)\n")
        self.assertEqual(self.codes(),[])
    def test_code_ignored(self):
        self.write("a.md","`[x](no.md)`\n```\n[y](no2.md)\n```\n"); self.assertEqual(self.codes(),[])
    def test_reference_links(self):
        self.write("a.md","[x][r] [y][missing]\n\n[r]: b.md\n"); self.write("b.md","# B\n")
        self.assertEqual(self.codes(),["UNDEFINED_REFERENCE"])
    def test_duplicate_reference(self):
        self.write("a.md","[x][r]\n[r]: b.md\n[r]: b.md\n"); self.write("b.md","# B\n")
        self.assertEqual(self.codes(),["DUPLICATE_REFERENCE"])
    def test_escapes_root(self):
        self.write("docs/a.md","[x](../../outside.md)\n"); self.assertEqual(self.codes(),["ESCAPES_ROOT"])
    def test_percent_and_spaces(self):
        self.write("a.md","[x](<my file.md>) [y](my%20file.md)\n"); self.write("my file.md","# F\n")
        self.assertEqual(self.codes(),[])
    def test_image_and_html(self):
        self.write("a.md","![i](img.png) <a href=\"gone.md\">g</a>\n")
        self.assertEqual(self.codes(),["MISSING_FILE","MISSING_FILE"])
    def test_directory_index(self):
        self.write("a.md","[d](docs/) [e](empty/)\n"); self.write("docs/README.md","# D\n")
        (self.root/"empty").mkdir()
        self.assertEqual(self.codes(),["MISSING_FILE"])
    def test_root_relative_and_empty(self):
        self.write("docs/a.md","[r](/b.md) [e]()\n"); self.write("b.md","# B\n")
        self.assertEqual(self.codes(),["EMPTY_TARGET"])
    def test_duplicate_heading_anchor(self):
        self.write("a.md","[x](b.md#same-1)\n"); self.write("b.md","# Same\n# Same\n")
        self.assertEqual(self.codes(),[])
    def test_slug_arabic(self): self.assertEqual(slug("قسم أول!"),"قسم-أول")
    # --- Muse 11 review regressions R1-R6 ---
    def test_r1_line_number_after_long_fence(self):
        body="# T\n```\n"+"\n".join(f"code {i}" for i in range(10))+"\n```\n[x](gone.md)\n"
        self.write("a.md",body)
        f=scan(self.root); self.assertEqual([(x.code,x.line) for x in f],[("MISSING_FILE",14)])
    def test_r2_heading_and_id_inside_code_not_anchors(self):
        self.write("a.md","[x](b.md#ghost) [y](b.md#also-ghost)\n")
        self.write("b.md","# Real\n```\n# Ghost\n<div id=\"also-ghost\"></div>\n```\n")
        self.assertEqual(self.codes(),["MISSING_ANCHOR","MISSING_ANCHOR"])
    def test_r2_inline_code_heading_text_counts(self):
        self.write("a.md","[x](b.md#using-slug-here)\n"); self.write("b.md","# Using `slug` here\n")
        self.assertEqual(self.codes(),[])
    def test_r3_slug_github_double_space_and_emoji(self):
        self.assertEqual(slug("A  B"),"a--b")
        self.assertEqual(slug("🚀 Start"),"-start")
        self.write("a.md","[x](b.md#a--b) [y](b.md#-start)\n")
        self.write("b.md","# A  B\n# 🚀 Start\n")
        self.assertEqual(self.codes(),[])
    def test_r4_data_href_and_data_src_ignored(self):
        self.write("a.md","<div data-href=\"gone.md\" data-src=\"gone.png\"></div> <a href=\"b.md\">b</a>\n")
        self.write("b.md","# B\n"); self.assertEqual(self.codes(),[])
    def test_r5_longer_fence_contains_shorter(self):
        self.write("a.md","````\n```\n[x](gone.md)\n```\n````\n[y](b.md)\n")
        self.write("b.md","# B\n"); self.assertEqual(self.codes(),[])
    def test_r5_tilde_fence_not_closed_by_backticks(self):
        self.write("a.md","~~~\n```\n[x](gone.md)\n~~~\n"); self.assertEqual(self.codes(),[])
    def test_r5_indented_code_ignored_but_paragraph_continuation_checked(self):
        self.write("a.md","Para.\n\n    [x](gone.md)\n\nText\n    [y](gone2.md)\n")
        self.assertEqual(self.codes(),["MISSING_FILE"])
    def test_r6_shortcut_reference_target_checked(self):
        self.write("a.md","[r]\n\n[r]: gone.md\n")
        f=scan(self.root); self.assertEqual([(x.code,x.line) for x in f],[("MISSING_FILE",3)])
    def test_r6_unused_definition_target_checked(self):
        self.write("a.md","No uses here.\n\n[unused]: gone.md\n")
        self.assertEqual(self.codes(),["MISSING_FILE"])
    def test_r6_collapsed_reference_and_footnote(self):
        self.write("a.md","[r][] and note[^1]\n\n[r]: b.md\n[^1]: a footnote, not a link\n")
        self.write("b.md","# B\n"); self.assertEqual(self.codes(),[])
    def test_json_root_echoed_as_given(self):
        self.write("a.md","[x](no.md)\n")
        r=subprocess.run([sys.executable,str(Path(__file__).parent/"docs_link_guard.py"),
                          ".","--format","json"],capture_output=True,text=True,cwd=self.root)
        self.assertEqual(json.loads(r.stdout)["root"],".")
    def test_cli_json_exit_codes(self):
        self.write("a.md","[x](no.md)\n")
        r=subprocess.run([sys.executable,str(Path(__file__).parent/"docs_link_guard.py"),
                          str(self.root),"--format","json"],capture_output=True,text=True)
        self.assertEqual(r.returncode,1); self.assertEqual(json.loads(r.stdout)["errors"],1)
if __name__=="__main__": unittest.main()
