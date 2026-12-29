import copy, json, subprocess, sys, tempfile, unittest, os
from conversation_attachment_limits_guard import check

BASE={"messages":[{"id":"msg-8f31c2","author":"m-7f3a91","conversation_id":"conv-41bd07",
"timestamp":"2026-12-28T14:00:00+00:00",
"limits":{"max_attachments":3,"max_file_bytes":1000,"max_total_bytes":2000,"allowed_types":["image/png","application/pdf"]},
"attachments":[{"id":"att-1a2b3c","name":"photo.png","content_type":"image/png","size_bytes":400,"sha256":"a"*64},
{"id":"att-4d5e6f","name":"report.pdf","content_type":"application/pdf","size_bytes":600}],
"declared_attachment_count":2,"declared_total_bytes":1000}]}

def codes(mut):
    d=copy.deepcopy(BASE); mut(d); return check(d)
def msg(d): return d["messages"][0]
def att(d,i=0): return d["messages"][0]["attachments"][i]

class Guard(unittest.TestCase):
    def test_clean(self): self.assertEqual(check(copy.deepcopy(BASE)),[])
    def test_no_attachments_clean(self):
        self.assertEqual(codes(lambda d:(msg(d).update(attachments=[],declared_attachment_count=0,declared_total_bytes=0))),[])
    def test_count_exceeded(self): self.assertIn("ATTACHMENT_COUNT_EXCEEDED",codes(lambda d:msg(d)["limits"].update(max_attachments=1)))
    def test_file_too_large(self): self.assertIn("ATTACHMENT_FILE_TOO_LARGE",codes(lambda d:att(d).update(size_bytes=1001)))
    def test_total_too_large(self): self.assertIn("ATTACHMENT_TOTAL_TOO_LARGE",codes(lambda d:msg(d)["limits"].update(max_total_bytes=900,max_file_bytes=900)))
    def test_type_not_allowed(self): self.assertIn("ATTACHMENT_TYPE_NOT_ALLOWED",codes(lambda d:att(d).update(name="photo.gif",content_type="image/gif")))
    def test_extension_mismatch(self): self.assertIn("ATTACHMENT_TYPE_EXTENSION_MISMATCH",codes(lambda d:att(d).update(name="photo.pdf")))
    def test_limits_missing(self): self.assertIn("ATTACHMENT_LIMITS_NOT_DECLARED",codes(lambda d:msg(d).pop("limits")))
    def test_limit_bool(self): self.assertIn("MAX_ATTACHMENTS_INVALID",codes(lambda d:msg(d)["limits"].update(max_attachments=True)))
    def test_limit_float(self): self.assertIn("MAX_FILE_BYTES_INVALID",codes(lambda d:msg(d)["limits"].update(max_file_bytes=1000.0)))
    def test_limit_str(self): self.assertIn("MAX_TOTAL_BYTES_INVALID",codes(lambda d:msg(d)["limits"].update(max_total_bytes="2000")))
    def test_limit_negative(self): self.assertIn("MAX_ATTACHMENTS_INVALID",codes(lambda d:msg(d)["limits"].update(max_attachments=-1)))
    def test_limits_inconsistent(self): self.assertIn("ATTACHMENT_LIMITS_INCONSISTENT",codes(lambda d:msg(d)["limits"].update(max_total_bytes=500)))
    def test_allowed_missing(self): self.assertIn("ALLOWED_TYPES_NOT_DECLARED",codes(lambda d:msg(d)["limits"].pop("allowed_types")))
    def test_allowed_empty(self): self.assertIn("ALLOWED_TYPES_EMPTY",codes(lambda d:msg(d)["limits"].update(allowed_types=[])))
    def test_allowed_wildcard(self): self.assertIn("ALLOWED_TYPE_INVALID",codes(lambda d:msg(d)["limits"].update(allowed_types=["image/*"])))
    def test_allowed_uppercase(self): self.assertIn("ALLOWED_TYPE_INVALID",codes(lambda d:msg(d)["limits"].update(allowed_types=["IMAGE/PNG","application/pdf"])))
    def test_allowed_duplicate(self): self.assertIn("DUPLICATE_ALLOWED_TYPE",codes(lambda d:msg(d)["limits"].update(allowed_types=["image/png","image/png","application/pdf"])))
    def test_size_bool(self): self.assertIn("ATTACHMENT_SIZE_INVALID",codes(lambda d:att(d).update(size_bytes=True)))
    def test_size_float(self): self.assertIn("ATTACHMENT_SIZE_INVALID",codes(lambda d:att(d).update(size_bytes=400.0)))
    def test_size_zero(self): self.assertIn("ATTACHMENT_SIZE_INVALID",codes(lambda d:att(d).update(size_bytes=0)))
    def test_size_missing(self): self.assertIn("ATTACHMENT_SIZE_NOT_DECLARED",codes(lambda d:att(d).pop("size_bytes")))
    def test_duplicate_id(self): self.assertIn("DUPLICATE_ATTACHMENT_ID",codes(lambda d:att(d,1).update(id="att-1a2b3c")))
    def test_duplicate_name_casefold(self): self.assertIn("DUPLICATE_ATTACHMENT_NAME",codes(lambda d:att(d,1).update(name="PHOTO.PNG",content_type="image/png")))
    def test_placeholder_id(self): self.assertIn("ATTACHMENT_WITHOUT_ID",codes(lambda d:att(d).update(id="tbd")))
    def test_placeholder_id_suffix_r1(self): self.assertIn("ATTACHMENT_WITHOUT_ID",codes(lambda d:att(d).update(id="tbd-1")))
    def test_author_placeholder_suffix_r1(self): self.assertIn("ATTACHMENT_AUTHOR_NOT_EXPLICIT",codes(lambda d:msg(d).update(author="unknown-1")))
    def test_conversation_placeholder_suffix_r1(self): self.assertIn("ATTACHMENT_CONVERSATION_NOT_EXPLICIT",codes(lambda d:msg(d).update(conversation_id="todo-2")))
    def test_placeholder_suffix_variants_r1(self):
        for v in ("none-1","null_2","placeholder-3","example-4","test-5","TBD-6","Unknown_7"):
            self.assertIn("ATTACHMENT_WITHOUT_ID",codes(lambda d,v=v:att(d).update(id=v)),v)
    def test_name_traversal(self): self.assertIn("ATTACHMENT_NAME_UNSAFE",codes(lambda d:att(d).update(name="../photo.png")))
    def test_name_hidden(self): self.assertIn("ATTACHMENT_NAME_UNSAFE",codes(lambda d:att(d).update(name=".photo.png")))
    def test_name_no_extension(self): self.assertIn("ATTACHMENT_NAME_WITHOUT_EXTENSION",codes(lambda d:att(d).update(name="photo")))
    def test_executable(self): self.assertIn("ATTACHMENT_TYPE_EXECUTABLE",codes(lambda d:att(d).update(name="photo.exe")))
    def test_double_extension(self): self.assertIn("ATTACHMENT_NAME_DOUBLE_EXTENSION",codes(lambda d:att(d).update(name="photo.exe.png")))
    def test_type_missing(self): self.assertIn("ATTACHMENT_TYPE_NOT_DECLARED",codes(lambda d:att(d).pop("content_type")))
    def test_type_wildcard(self): self.assertIn("ATTACHMENT_TYPE_INVALID",codes(lambda d:att(d).update(content_type="image/*")))
    def test_sha_invalid(self): self.assertIn("ATTACHMENT_SHA256_INVALID",codes(lambda d:att(d).update(sha256="A"*64)))
    def test_declared_count_bool(self): self.assertIn("ATTACHMENT_COUNT_MISMATCH",codes(lambda d:msg(d).update(declared_attachment_count=True)))
    def test_declared_total_mismatch(self): self.assertIn("ATTACHMENT_TOTAL_MISMATCH",codes(lambda d:msg(d).update(declared_total_bytes=999)))
    def test_unknown_field(self): self.assertIn("UNKNOWN_FIELD",codes(lambda d:att(d).update(extra=1)))
    def test_secret_literal(self): self.assertIn("SECRET_LITERAL",codes(lambda d:att(d).update(name="sk-abcdefgh1234.png")))
    def test_author_placeholder(self): self.assertIn("ATTACHMENT_AUTHOR_NOT_EXPLICIT",codes(lambda d:msg(d).update(author="user")))
    def test_timestamp_no_zone(self): self.assertIn("INVALID_TIMESTAMP",codes(lambda d:msg(d).update(timestamp="2026-12-28T14:00:00")))
    def test_empty(self): self.assertIn("ATTACHMENT_MESSAGES_EMPTY",check({"messages":[]}))
    def test_cli_absent_exit2(self):
        r=subprocess.run([sys.executable,"conversation_attachment_limits_guard.py","samples/absent.json"],capture_output=True,text=True)
        self.assertEqual(r.returncode,2); self.assertIn("INPUT_UNREADABLE",r.stdout)
    def test_cli_duplicate_keys_exit2(self):
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f:
            f.write('{"messages":[],"messages":[]}'); p=f.name
        try:
            r=subprocess.run([sys.executable,"conversation_attachment_limits_guard.py",p],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
        finally: os.unlink(p)

if __name__=="__main__": unittest.main()
