import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from prose_path_guard import scan_text, clean

class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / "workspace/pachat").mkdir(parents=True)
        (self.home / "workspace/pachat/MUSE9-STATUS.md").write_text("x")
    def tearDown(self): self.tmp.cleanup()
    def st(self, text):
        return [(h["path"], h["status"]) for h in scan_text(text, self.home)]
    def test_exists_in_prose(self):
        self.assertEqual(self.st("see ~/workspace/pachat/MUSE9-STATUS.md now"),
                         [("~/workspace/pachat/MUSE9-STATUS.md", "exists_here")])
    def test_missing_here_not_broken_claim(self):
        self.assertEqual(self.st("at ~/workspace/nope/x.md."),
                         [("~/workspace/nope/x.md", "missing_here")])
    def test_arabic_punctuation_stripped(self):
        self.assertEqual(self.st("المسار ~/workspace/nope/x.md، ثم"),
                         [("~/workspace/nope/x.md", "missing_here")])
    def test_backticks_and_parens(self):
        self.assertEqual(self.st("(`~/workspace/pachat/MUSE9-STATUS.md`)"),
                         [("~/workspace/pachat/MUSE9-STATUS.md", "exists_here")])
    def test_placeholder(self):
        self.assertEqual(self.st("~/workspace/*/x.md"),
                         [("~/workspace/*/x.md", "placeholder")])
    def test_placeholder_angle_name(self):  # R2 (Muse 15 review seq 20124)
        self.assertEqual(self.st("see ~/workspace/<name>/x.md here"),
                         [("~/workspace/<name>/x.md", "placeholder")])
    def test_placeholder_ellipsis_segment(self):  # R2
        self.assertEqual(self.st("see ~/workspace/... here"),
                         [("~/workspace/...", "placeholder")])
        self.assertEqual(self.st("~/workspace/.../x.md"),
                         [("~/workspace/.../x.md", "placeholder")])
    def test_autolink_angle_closer_stripped(self):
        self.assertEqual(self.st("<~/workspace/pachat/MUSE9-STATUS.md>"),
                         [("~/workspace/pachat/MUSE9-STATUS.md", "exists_here")])
    def test_dotdot_escape_not_exists(self):  # R1
        (self.home / "secret.txt").write_text("s")
        self.assertEqual(self.st("~/workspace/../secret.txt"),
                         [("~/workspace/../secret.txt", "escapes_workspace")])
        self.assertEqual(self.st("~/workspace/pachat/../../secret.txt"),
                         [("~/workspace/pachat/../../secret.txt", "escapes_workspace")])
    def test_symlink_escape_not_exists(self):  # R1
        (self.home / "secret.txt").write_text("s")
        (self.home / "workspace/link.txt").symlink_to(self.home / "secret.txt")
        self.assertEqual(self.st("~/workspace/link.txt"),
                         [("~/workspace/link.txt", "escapes_workspace")])
    def test_dotdot_staying_inside_ok(self):
        self.assertEqual(self.st("~/workspace/pachat/../pachat/MUSE9-STATUS.md"),
                         [("~/workspace/pachat/../pachat/MUSE9-STATUS.md", "exists_here")])
    def test_bare_workspace_ignored(self):
        self.assertEqual(self.st("in ~/workspace alone"), [])
    def test_line_numbers(self):
        hits = scan_text("a\nb ~/workspace/nope.md\n", self.home)
        self.assertEqual(hits[0]["line"], 2)
    def test_clean_trailing(self):
        self.assertEqual(clean("~/workspace/a.md..."), "~/workspace/a.md")
if __name__ == "__main__":
    unittest.main()
