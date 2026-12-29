import copy, unittest
from knowledge_import_receipt_guard import check, loads_strict, DuplicateJSONKey
CLEAN={"actor":"Muse 17","scope":"knowledge:group:WJbEHTqIp36WyDvi","source":"declared-upload","filename":"example.md","fingerprint":"a"*64,"timestamp":"2026-12-28T15:21:39+02:00","status":"imported"}
class T(unittest.TestCase):
    def c(self,**kw):
        d=copy.deepcopy(CLEAN); d.update(kw); return check(d)
    def test_clean(self): self.assertEqual(check(CLEAN),[])
    def test_actor(self): self.assertIn("IMPORT_WITHOUT_ACTOR",self.c(actor=""))
    def test_scope_missing(self): self.assertIn("IMPORT_WITHOUT_SCOPE",self.c(scope=""))
    def test_scope_wild(self): self.assertIn("IMPORT_SCOPE_NOT_EXPLICIT",self.c(scope="knowledge:*"))
    def test_scope_partial(self): self.assertIn("IMPORT_SCOPE_NOT_EXPLICIT",self.c(scope="knowledge:"))
    def test_source(self): self.assertIn("IMPORT_WITHOUT_SOURCE",self.c(source=""))
    def test_filename_missing(self): self.assertIn("IMPORT_WITHOUT_FILENAME",self.c(filename=""))
    def test_filename_pattern(self): self.assertIn("IMPORT_FILENAME_NOT_EXPLICIT",self.c(filename="*.md"))
    def test_filename_path(self): self.assertIn("IMPORT_FILENAME_NOT_EXPLICIT",self.c(filename="a/b.md"))
    def test_fingerprint(self): self.assertIn("IMPORT_FINGERPRINT_INVALID",self.c(fingerprint="abc"))
    def test_ts_missing(self): self.assertIn("IMPORT_WITHOUT_TIMESTAMP",self.c(timestamp=""))
    def test_ts_zone(self): self.assertIn("IMPORT_TIMESTAMP_WITHOUT_ZONE",self.c(timestamp="2026-12-28T15:21:39"))
    def test_ts_z(self): self.assertEqual(self.c(timestamp="2026-12-28T13:21:39Z"),[])
    def test_status(self): self.assertIn("IMPORT_WITHOUT_STATUS",self.c(status=""))
    def test_secret_nested(self): self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",self.c(meta={"api_key":"literal-value"}))
    def test_secret_camel(self): self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",self.c(meta={"accessToken":"literal-value"}))
    def test_secret_placeholder(self): self.assertEqual(self.c(meta={"token":"<redacted>"}),[])
    def test_status_undeclared(self): self.assertIn("IMPORT_STATUS_NOT_DECLARED",self.c(status="whatever"))
    def test_ts_invalid_zoned(self): self.assertIn("IMPORT_TIMESTAMP_INVALID",self.c(timestamp="not-a-date+02:00"))
    def test_secret_ghp_free(self): self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",self.c(note="ghp_"+"A"*36))
    def test_secret_bracket_placeholder(self): self.assertEqual(self.c(meta={"token":"[redacted]"}),[])
    def test_not_object(self): self.assertEqual(check([]),["IMPORT_RECEIPT_NOT_OBJECT"])
    def test_duplicate_json_key(self):
        with self.assertRaises(DuplicateJSONKey): loads_strict('{"actor":"a","actor":"b"}')
    def test_duplicate_json_key_nested(self):
        with self.assertRaises(DuplicateJSONKey): loads_strict('{"meta":{"x":1,"x":2}}')
    def test_actor_tbd_placeholder(self): self.assertIn("IMPORT_ACTOR_PLACEHOLDER",self.c(actor="tbd"))
    def test_actor_unknown_placeholder(self): self.assertIn("IMPORT_ACTOR_PLACEHOLDER",self.c(actor=" Unknown "))
    def test_secret_numeric(self): self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",self.c(meta={"token":123456}))
    def test_secret_numeric_float(self): self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",self.c(meta={"api_key":1.5}))
    def test_secret_passwd(self): self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",self.c(meta={"passwd":"literal-value"}))
    def test_secret_authtoken(self): self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",self.c(meta={"authToken":"literal-value"}))
if __name__=="__main__": unittest.main()
