import json, tempfile, time, unittest
from pathlib import Path
from locale_fallback_guard import check, main
def codes(d): return [i.code for i in check(d)]
GOOD={"default":"en","locales":{
 "en":{"fallback":None,"keys":["hello","bye"]},
 "ar":{"fallback":"en","keys":["hello","bye"]},
 "ar_EG":{"fallback":"ar","keys":["hello"]}}}
def cli(text):
    with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f:
        f.write(text); name=f.name
    try: return main([name])
    finally: Path(name).unlink()
class Guard(unittest.TestCase):
    def test_good_chain_partial_keys_resolve(self): self.assertEqual(codes(GOOD),[])
    def test_missing_default(self):
        d={"default":"fr","locales":{"en":{"fallback":None,"keys":[]}}}
        self.assertIn("MISSING_DEFAULT",codes(d))
    def test_unknown_fallback(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[]},"ar":{"fallback":"xx","keys":[]}}}
        self.assertIn("UNKNOWN_FALLBACK",codes(d))
    def test_self_fallback(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[]},"ar":{"fallback":"ar","keys":[]}}}
        self.assertIn("SELF_FALLBACK",codes(d))
    def test_cycle(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[]},"ar":{"fallback":"ur","keys":[]},"ur":{"fallback":"ar","keys":[]}}}
        self.assertIn("FALLBACK_CYCLE",codes(d))
    def test_chain_not_to_default(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[]},"ar":{"fallback":None,"keys":[]}}}
        self.assertIn("CHAIN_NOT_TO_DEFAULT",codes(d))
    def test_unresolvable_key_positive_on_broken_chain(self):
        # UNRESOLVABLE_KEY is a companion diagnostic: it fires when the chain
        # is broken (unknown fallback), alongside UNKNOWN_FALLBACK and
        # CHAIN_NOT_TO_DEFAULT; a chain reaching default resolves by definition.
        d={"default":"en","locales":{"en":{"fallback":None,"keys":["a","b"]},"ar":{"fallback":"xx","keys":["a"]}}}
        got=codes(d)
        self.assertIn("UNRESOLVABLE_KEY",got)
        self.assertIn("UNKNOWN_FALLBACK",got)
        self.assertIn("CHAIN_NOT_TO_DEFAULT",got)
        d2={"default":"en","locales":{"en":{"fallback":None,"keys":["a","b"]},"ar":{"fallback":"en","keys":["a"]}}}
        self.assertNotIn("UNRESOLVABLE_KEY",codes(d2))
    def test_duplicate_key(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":["a","a"]}}}
        self.assertIn("DUPLICATE_KEY",codes(d))
    def test_invalid_tag(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[]},"arabic!":{"fallback":"en","keys":[]}}}
        self.assertIn("INVALID_TAG",codes(d))
    def test_invalid_structure_top(self): self.assertIn("INVALID_STRUCTURE",codes([1]))
    def test_invalid_structure_locales(self): self.assertIn("INVALID_STRUCTURE",codes({"default":"en","locales":{}}))
    def test_keys_not_strings(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[1]}}}
        self.assertIn("INVALID_STRUCTURE",codes(d))
    def test_default_with_fallback_cycle(self):
        d={"default":"en","locales":{"en":{"fallback":"ar","keys":[]},"ar":{"fallback":"en","keys":[]}}}
        self.assertIn("FALLBACK_CYCLE",codes(d))
    def test_hyphen_tag_ok(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[]},"pt-BR":{"fallback":"en","keys":[]}}}
        self.assertEqual(codes(d),[])
    # R1: duplicate JSON object keys rejected at any level (CLI).
    def test_cli_duplicate_locale_key_rejected(self):
        text='{"default":"en","locales":{"en":{"fallback":"xx","keys":[]},"en":{"fallback":null,"keys":[]}}}'
        self.assertEqual(cli(text),1)
    def test_cli_duplicate_default_key_rejected(self):
        text='{"default":"xx","default":"en","locales":{"en":{"fallback":null,"keys":[]}}}'
        self.assertEqual(cli(text),1)
    def test_cli_good_exit_zero(self):
        self.assertEqual(cli(json.dumps(GOOD)),0)
    # R2: canonical tag uniqueness across case/separator forms.
    def test_duplicate_locale_canonical_forms(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keys":[]},
            "ar_eg":{"fallback":"en","keys":[]},"ar_EG":{"fallback":"en","keys":[]},
            "ar-eg":{"fallback":"en","keys":[]}}}
        self.assertEqual(codes(d).count("DUPLICATE_LOCALE"),2)
    def test_three_letter_language_and_case_forms(self):
        d={"default":"EN","locales":{"en":{"fallback":None,"keys":[]},
            "eng":{"fallback":"EN","keys":[]},"ar-eg":{"fallback":"en","keys":[]}}}
        self.assertEqual(codes(d),[])
    # R3: required fallback/keys in every entry.
    def test_missing_keys_field_rejected(self):
        d={"default":"en","locales":{"en":{}}}
        self.assertIn("INVALID_STRUCTURE",codes(d))
    def test_missing_fallback_field_rejected(self):
        d={"default":"en","locales":{"en":{"keys":[]}}}
        self.assertIn("INVALID_STRUCTURE",codes(d))
    def test_misspelled_keys_field_rejected(self):
        d={"default":"en","locales":{"en":{"fallback":None,"keyz":["a"]},
            "ar":{"fallback":"en","keys":[]}}}
        self.assertIn("INVALID_STRUCTURE",codes(d))
    # R5: long chain and many keys stay fast (memoized outcome, Counter).
    def test_long_chain_fast(self):
        n=3000
        # 2-3 letter tags only: build chain over generated valid tags.
        tags=[]
        for i in range(n):
            tags.append(chr(97+i//676%26)+chr(97+i//26%26)+chr(97+i%26))
        locales={tags[0]:{"fallback":"en","keys":[]}}
        for a,b in zip(tags[1:],tags): locales[a]={"fallback":b,"keys":[]}
        locales["en"]={"fallback":None,"keys":["a"]}
        d={"default":"en","locales":locales}
        start=time.time(); self.assertEqual(codes(d),[]); self.assertLess(time.time()-start,5)
    def test_many_keys_duplicate_fast(self):
        keys=[f"k{i}" for i in range(20000)]+["k0"]
        d={"default":"en","locales":{"en":{"fallback":None,"keys":keys}}}
        start=time.time(); self.assertIn("DUPLICATE_KEY",codes(d)); self.assertLess(time.time()-start,5)
if __name__=="__main__": unittest.main()
