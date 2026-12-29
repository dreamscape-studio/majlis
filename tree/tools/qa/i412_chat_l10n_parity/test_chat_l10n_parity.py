import json, tempfile, unittest
from pathlib import Path
from chat_l10n_parity import check, main

KEYS = ["chatTitle", "chatSend", "chatEmptyState"]
LOCALES = ["ar","en","fr","de","es","it","pt","ru","tr","fa","ur","hi","zh","ja"]  # test fixture only

def write_set(d, mutate=None):
    paths = []
    for loc in LOCALES:
        data = {"@@locale": loc, **{k: f"{k}-{loc}" for k in KEYS}, "homeTitle": "x"}
        if mutate: mutate(loc, data)
        p = Path(d) / f"app_{loc}.arb"
        p.write_text(json.dumps(data), encoding="utf-8"); paths.append(p)
    return paths

class Parity(unittest.TestCase):
    def run_check(self, mutate=None, keys=KEYS, expected=None, paths=None):
        with tempfile.TemporaryDirectory() as d:
            ps = paths if paths is not None else write_set(d, mutate)
            return check(ps, keys, expected_locales=expected)
    def codes(self, v): return [x["code"] for x in v]
    def test_clean_14_pass(self):
        v, locs = self.run_check(); self.assertEqual(v, []); self.assertEqual(len(locs), 14)
    def test_planted_missing_rejected(self):
        v,_ = self.run_check(lambda loc,data: data.pop("chatSend") if loc=="ar" else None)
        self.assertIn("MISSING_CHAT_KEY", self.codes(v))
        self.assertTrue(any(x.get("key")=="chatSend" and x.get("locale")=="ar" for x in v))
    def test_extra_chat_key_rejected(self):
        v,_ = self.run_check(lambda loc,data: data.update(chatSurprise="x") if loc=="en" else None)
        self.assertIn("EXTRA_CHAT_KEY", self.codes(v))
    def test_non_chat_extra_allowed(self):
        v,_ = self.run_check(lambda loc,data: data.update(settingsTitle="x"))
        self.assertEqual(v, [])
    def test_thirteen_locales_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            v,_ = check(write_set(d)[:13], KEYS); self.assertIn("LOCALE_COUNT", self.codes(v))
    def test_empty_value_rejected(self):
        v,_ = self.run_check(lambda loc,data: data.update(chatTitle="  ") if loc=="fr" else None)
        self.assertIn("EMPTY_CHAT_VALUE", self.codes(v))
    def test_duplicate_declared_rejected(self):
        v,_ = self.run_check(keys=KEYS+["chatSend"]); self.assertIn("DUPLICATE_DECLARED_KEY", self.codes(v))
    def test_declared_without_prefix_rejected(self):
        v,_ = self.run_check(keys=KEYS+["homeTitle"]); self.assertIn("DECLARED_KEY_WITHOUT_PREFIX", self.codes(v))
    def test_expected_locales_mismatch_named(self):
        v,_ = self.run_check(expected=LOCALES[:-1]+["ko"])
        self.assertIn("MISSING_LOCALE", self.codes(v)); self.assertIn("EXTRA_LOCALE", self.codes(v))
    def test_duplicate_json_key_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            ps = write_set(d)
            ps[0].write_text('{"@@locale":"ar","chatTitle":"a","chatTitle":"b","chatSend":"s","chatEmptyState":"e"}', encoding="utf-8")
            v,_ = check(ps, KEYS); self.assertIn("DUPLICATE_JSON_KEY", self.codes(v))
    def test_cli_clean_and_planted_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            write_set(d)
            kf = Path(d)/"keys.txt"; kf.write_text("\n".join(KEYS), encoding="utf-8")
            self.assertEqual(main([d, "--declared-keys", str(kf)]), 0)
            p = Path(d)/"app_ar.arb"; data = json.loads(p.read_text()); del data["chatSend"]
            p.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(main([d, "--declared-keys", str(kf)]), 1)
    def test_cli_no_input_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            kf = Path(d)/"keys.txt"; kf.write_text("chatTitle", encoding="utf-8")
            self.assertEqual(main([d, "--declared-keys", str(kf)]), 2)

if __name__ == "__main__":
    unittest.main()
