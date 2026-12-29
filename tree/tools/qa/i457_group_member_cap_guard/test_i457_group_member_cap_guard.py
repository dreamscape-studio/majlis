import unittest, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from i457_group_member_cap_guard import check, main
def base(**kw):
    d={"group_id":"g1","member_cap":3,"members":["a","b"],"pending_invites":["c"],"proposed_additions":[]}
    d.update(kw); return d
class T(unittest.TestCase):
    def test_clean(self): self.assertEqual(check(base()),[])
    def test_at_cap_pending_ok(self): self.assertEqual(check(base(member_cap=3)),[])
    def test_exceeded(self): self.assertIn("MEMBER_CAP_EXCEEDED",check(base(members=["a","b","c","d"],pending_invites=[])))
    def test_pending_exceeds(self): self.assertIn("MEMBER_CAP_EXCEEDED_WITH_PENDING",check(base(pending_invites=["c","d"])))
    def test_proposed_exceeds(self): self.assertIn("MEMBER_CAP_EXCEEDED_WITH_PROPOSED",check(base(proposed_additions=["d"])))
    def test_proposed_pending_member_ok(self): self.assertEqual(check(base(proposed_additions=["c"])),[])
    def test_dup_member(self): self.assertIn("MEMBER_DUPLICATE",check(base(members=["a","a"])))
    def test_dup_pending(self): self.assertIn("PENDING_INVITE_DUPLICATE",check(base(member_cap=5,pending_invites=["c","c"])))
    def test_pending_already_member(self): self.assertIn("PENDING_INVITE_ALREADY_MEMBER",check(base(pending_invites=["a"])))
    def test_bad_cap(self): self.assertIn("MEMBER_CAP_MISSING_OR_INVALID",check(base(member_cap=0)))
    def test_bool_cap(self): self.assertIn("MEMBER_CAP_MISSING_OR_INVALID",check(base(member_cap=True)))
    def test_missing_group(self): self.assertIn("GROUP_ID_MISSING_OR_INVALID",check(base(group_id="")))
    def test_secret(self): self.assertIn("SECRET_FIELD_PRESENT",check(base(nested={"api_key":"x"})))
    def test_not_object(self): self.assertEqual(check([]),["RECEIPT_NOT_OBJECT"])
    def test_invalid_member(self): self.assertIn("MEMBER_ID_INVALID",check(base(members=["a",123])))
    def test_placeholder_ids(self):
        for bad in ("tbd","*","unknown","<group-id>","your-group"):
            self.assertIn("GROUP_ID_MISSING_OR_INVALID",check(base(group_id=bad)))
        self.assertIn("MEMBER_ID_INVALID",check(base(members=["a","placeholder"])))
        self.assertIn("PENDING_INVITE_ID_INVALID",check(base(pending_invites=["tbd"])))
    def test_whitespace_duplicate(self):
        self.assertIn("MEMBER_ID_INVALID",check(base(members=["a"," a "])))
        self.assertIn("PENDING_INVITE_ID_INVALID",check(base(pending_invites=[" a"])))
    def test_secret_literal_free_field(self):
        for note in ("Bearer abcdef123456","sk-abcdefgh1234","ghp_abcdefgh1234"):
            self.assertIn("SECRET_LITERAL_PRESENT",check(base(note=note)))
        self.assertEqual(check(base(note="[redacted]")),[])
    def test_duplicate_json_key(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f:
            f.write('{"group_id":"g1","member_cap":3,"member_cap":99,"members":[],"pending_invites":[]}'); path=f.name
        self.assertEqual(main(["guard",path]),2)
if __name__=="__main__": unittest.main()
