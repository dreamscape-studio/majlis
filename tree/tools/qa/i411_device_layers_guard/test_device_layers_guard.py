import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from device_layers_guard import check_text, check_path

def decl(stage="always", claimed="0/5", **over):
    layers = {n: {"status": "NOT_RUN", "evidence": ""}
              for n in ("github_actions", "wasmdroid", "f1", "f2", "f3")}
    for k, v in over.items():
        layers[k] = v
    return json.dumps({"stage": stage, "claimed_count": claimed, "layers": layers})

EV = "run-12345 sha256:abcdef0123456789"

class GuardTests(unittest.TestCase):
    def codes(self, text):
        return check_text(text)
    def test_clean_zero_of_five(self):
        self.assertEqual(self.codes(decl()), (0, []))
    def test_always_pass_with_evidence(self):
        c, v = self.codes(decl(claimed="2/5",
            github_actions={"status": "PASS", "evidence": EV},
            wasmdroid={"status": "PASS", "evidence": EV}))
        self.assertEqual((c, v), (0, []))
    def test_pass_without_evidence_rejected(self):
        c, v = self.codes(decl(claimed="1/5",
            github_actions={"status": "PASS", "evidence": ""}))
        self.assertEqual(c, 1); self.assertIn("PASS_WITHOUT_EVIDENCE:github_actions", v)
    def test_pass_placeholder_evidence_rejected(self):
        for ph in ("TODO", "TBD", "-", "none", "short"):
            c, v = self.codes(decl(claimed="0/5",
                wasmdroid={"status": "PASS", "evidence": ph}))
            self.assertIn("PASS_WITHOUT_EVIDENCE:wasmdroid", v, ph)
    def test_claimed_five_without_evidence_rejected(self):
        c, v = self.codes(decl(claimed="5/5"))
        self.assertEqual(c, 1)
        self.assertTrue(any(x.startswith("COUNT_MISMATCH") for x in v))
    def test_count_mismatch_underclaim(self):
        c, v = self.codes(decl(claimed="0/5",
            github_actions={"status": "PASS", "evidence": EV}))
        self.assertTrue(any(x.startswith("COUNT_MISMATCH") for x in v))
    def test_missing_always_layer(self):
        d = json.loads(decl()); del d["layers"]["wasmdroid"]
        c, v = self.codes(json.dumps(d))
        self.assertIn("MISSING_ALWAYS_LAYER:wasmdroid", v)
    def test_final_layer_early(self):
        c, v = self.codes(decl(claimed="1/5",
            f1={"status": "PASS", "evidence": EV}))
        self.assertTrue(any(x.startswith("FINAL_LAYER_EARLY") for x in v))
    def test_final_all_evidenced_ok(self):
        over = {n: {"status": "PASS", "evidence": EV}
                for n in ("github_actions", "wasmdroid", "f1", "f2", "f3")}
        self.assertEqual(self.codes(decl(stage="final", claimed="5/5", **over)), (0, []))
    def test_final_incomplete(self):
        c, v = self.codes(decl(stage="final"))
        self.assertEqual(sum(x.startswith("FINAL_INCOMPLETE") for x in v), 5)
    def test_layer_count_not_five(self):
        d = json.loads(decl()); d["layers"]["extra"] = {"status": "NOT_RUN", "evidence": ""}
        c, v = self.codes(json.dumps(d))
        self.assertTrue(any(x.startswith("LAYER_COUNT_NOT_5") for x in v))
    def test_invalid_stage_status_count(self):
        c, v = self.codes(decl(stage="later", claimed="6/5",
            github_actions={"status": "OK", "evidence": EV}))
        self.assertIn("INVALID_STAGE", v); self.assertIn("INVALID_CLAIMED_COUNT", v)
        self.assertTrue(any(x.startswith("INVALID_STATUS") for x in v))
    def test_duplicate_keys_fail_closed(self):
        self.assertEqual(self.codes('{"stage":"always","stage":"final"}')[0], 2)
    def test_invalid_json_and_non_object(self):
        self.assertEqual(self.codes("{nope")[0], 2)
        self.assertEqual(self.codes("[1,2]")[0], 2)
    def test_missing_layers(self):
        c, v = self.codes('{"stage":"always","claimed_count":"0/5"}')
        self.assertIn("MISSING_LAYERS", v)
    def test_no_input_echo(self):
        token = "SECRETTOKEN123456"
        c, v = self.codes(decl(claimed="1/5",
            **{token: {"status": "PASS", "evidence": ""}}))
        self.assertNotIn(token, " ".join(v))
    def test_file_failures_exit2(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            self.assertEqual(check_path(p / "missing.json")[0], 2)
            self.assertEqual(check_path(p)[0], 2)
            (p / "empty.json").write_text("  ")
            self.assertEqual(check_path(p / "empty.json")[0], 2)
            (p / "bad.json").write_bytes(b"\xff\xfe{}")
            self.assertEqual(check_path(p / "bad.json")[0], 2)
    def test_cli_batch_exit2_dominates_and_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "clean.json").write_text(decl())
            (p / "planted.json").write_text(decl(claimed="5/5"))
            script = str(Path(__file__).parent / "device_layers_guard.py")
            r = subprocess.run([sys.executable, script, "--format", "json",
                                str(p / "clean.json"), str(p / "planted.json")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertEqual(json.loads(r.stdout)["exit"], 1)
            r = subprocess.run([sys.executable, script,
                                str(p / "planted.json"), str(p / "missing.json")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)

if __name__ == "__main__":
    unittest.main()
