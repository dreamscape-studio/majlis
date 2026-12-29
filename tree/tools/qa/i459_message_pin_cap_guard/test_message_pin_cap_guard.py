import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from message_pin_cap_guard import check_document, check_file

CLEAN={"conversation_id":"conv-1","cap":3,"authorized_pinners":["admin1","admin2"],
 "declared_count":2,"timestamp":"2026-12-20T02:00:00+02:00",
 "pinned":[{"message_id":"msg-1","pinned_by":"admin1"},{"message_id":"msg-2","pinned_by":"admin2"}]}
def doc(**kw):
    d=copy.deepcopy(CLEAN); d.update(kw); return d
def codes(d): return check_document(d)
class PinCap(unittest.TestCase):
    def test_clean(self): self.assertEqual(codes(CLEAN),[])
    def test_empty_pins_ok(self): self.assertEqual(codes(doc(pinned=[],declared_count=0)),[])
    def test_at_cap_ok(self):
        d=doc(pinned=CLEAN["pinned"]+[{"message_id":"msg-3","pinned_by":"admin1"}],declared_count=3)
        self.assertEqual(codes(d),[])
    def test_no_conversation(self):
        d=doc(); del d["conversation_id"]; self.assertIn("PIN_WITHOUT_CONVERSATION",codes(d))
    def test_placeholder_conversation(self): self.assertIn("PIN_WITHOUT_CONVERSATION",codes(doc(conversation_id="tbd")))
    def test_wildcard_conversation(self): self.assertIn("PIN_CONVERSATION_NOT_EXPLICIT",codes(doc(conversation_id="conv-*")))
    def test_no_cap(self):
        d=doc(); del d["cap"]; self.assertIn("PIN_WITHOUT_CAP",codes(d))
    def test_cap_zero(self): self.assertIn("PIN_CAP_INVALID",codes(doc(cap=0)))
    def test_cap_bool(self): self.assertIn("PIN_CAP_INVALID",codes(doc(cap=True)))
    def test_cap_string(self): self.assertIn("PIN_CAP_INVALID",codes(doc(cap="3")))
    def test_over_cap(self): self.assertIn("PIN_COUNT_OVER_CAP",codes(doc(cap=1)))
    def test_no_authorized(self):
        d=doc(); del d["authorized_pinners"]; self.assertIn("PIN_WITHOUT_AUTHORIZED",codes(d))
    def test_empty_authorized(self): self.assertIn("PIN_WITHOUT_AUTHORIZED",codes(doc(authorized_pinners=[])))
    def test_wildcard_authorized(self): self.assertIn("PIN_AUTHORIZED_NOT_EXPLICIT",codes(doc(authorized_pinners=["*"])))
    def test_duplicate_authorized(self): self.assertIn("DUPLICATE_AUTHORIZED_PINNER",codes(doc(authorized_pinners=["admin1","admin1","admin2"])))
    def test_missing_pins(self):
        d=doc(); del d["pinned"]; self.assertIn("MISSING_PINS",codes(d))
    def test_pin_no_message(self): self.assertIn("PIN_WITHOUT_MESSAGE",codes(doc(pinned=[{"pinned_by":"admin1"}],declared_count=1)))
    def test_pin_wildcard_message(self): self.assertIn("PIN_MESSAGE_NOT_EXPLICIT",codes(doc(pinned=[{"message_id":"*","pinned_by":"admin1"}],declared_count=1)))
    def test_duplicate_pin(self):
        d=doc(pinned=[{"message_id":"msg-1","pinned_by":"admin1"},{"message_id":"msg-1","pinned_by":"admin2"}])
        self.assertIn("DUPLICATE_PIN",codes(d))
    def test_pin_no_pinner(self): self.assertIn("PIN_WITHOUT_PINNER",codes(doc(pinned=[{"message_id":"msg-1"}],declared_count=1)))
    def test_pinner_wildcard(self): self.assertIn("PIN_PINNER_NOT_EXPLICIT",codes(doc(pinned=[{"message_id":"msg-1","pinned_by":"all"}],declared_count=1)))
    def test_pinner_not_authorized(self): self.assertIn("PINNER_NOT_AUTHORIZED",codes(doc(pinned=[{"message_id":"msg-1","pinned_by":"member9"}],declared_count=1)))
    def test_deleted_message(self): self.assertIn("PIN_DELETED_MESSAGE",codes(doc(pinned=[{"message_id":"msg-1","pinned_by":"admin1","deleted":True}],declared_count=1)))
    def test_count_mismatch(self): self.assertIn("PIN_COUNT_MISMATCH",codes(doc(declared_count=5)))
    def test_count_negative(self): self.assertIn("PIN_COUNT_MISMATCH",codes(doc(declared_count=-1)))
    def test_no_timestamp(self):
        d=doc(); del d["timestamp"]; self.assertIn("MISSING_TIMESTAMP",codes(d))
    def test_naive_timestamp(self): self.assertIn("INVALID_TIMESTAMP",codes(doc(timestamp="2026-12-20T02:00:00")))
    def test_future_timestamp(self): self.assertIn("TIMESTAMP_IN_FUTURE",codes(doc(timestamp="2999-01-01T00:00:00+00:00")))
    def test_secret_literal(self): self.assertIn("SECRET_LITERAL",codes(doc(apiKey="live-value-123456")))
    def test_secret_redacted_ok(self): self.assertNotIn("SECRET_LITERAL",codes(doc(apiKey="[redacted]")))
    def test_deleted_string(self): self.assertIn("PIN_DELETED_MESSAGE",codes(doc(pinned=[{"message_id":"msg-1","pinned_by":"admin1","deleted":"true"}],declared_count=1)))
    def test_deleted_one(self): self.assertIn("PIN_DELETED_MESSAGE",codes(doc(pinned=[{"message_id":"msg-1","pinned_by":"admin1","deleted":1}],declared_count=1)))
    def test_deleted_false_ok(self): self.assertEqual(codes(doc(pinned=[{"message_id":"msg-1","pinned_by":"admin1","deleted":False}],declared_count=1)),[])
    def test_no_declared_count(self):
        d=doc(); del d["declared_count"]; self.assertIn("PIN_WITHOUT_DECLARED_COUNT",codes(d))
    def test_non_dict(self): self.assertTrue(codes([]))
    def test_missing_file_exit2(self):
        code,c=check_file("/nonexistent/i459.json"); self.assertEqual((code,c),(2,["UNREADABLE_INPUT"]))
    def test_duplicate_json_key_exit2(self):
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f:
            f.write('{"cap":1,"cap":2}'); p=f.name
        self.assertEqual(check_file(p)[0],2)
    def test_cli_clean_planted(self):
        here=Path(__file__).parent
        r=subprocess.run([sys.executable,str(here/"message_pin_cap_guard.py"),str(here/"samples/clean.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        r=subprocess.run([sys.executable,str(here/"message_pin_cap_guard.py"),str(here/"samples/planted.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(len(json.loads(r.stdout)["codes"]),8,r.stdout)
if __name__=="__main__": unittest.main()
