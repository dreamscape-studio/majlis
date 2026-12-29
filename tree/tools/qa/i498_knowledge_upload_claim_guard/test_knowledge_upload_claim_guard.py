import subprocess, sys, tempfile, os, unittest
HERE=os.path.dirname(os.path.abspath(__file__))
GUARD=os.path.join(HERE,"knowledge_upload_claim_guard.py")
def run(text=None,path=None):
    if path is None:
        fd,path=tempfile.mkstemp(suffix=".md"); os.write(fd,text.encode()); os.close(fd)
        try: return subprocess.run([sys.executable,GUARD,path],capture_output=True,text=True)
        finally: os.unlink(path)
    return subprocess.run([sys.executable,GUARD,path],capture_output=True,text=True)
class Guard(unittest.TestCase):
    def code(self,text): return run(text).returncode
    def test_clean_name_size(self): self.assertEqual(0,self.code("Uploaded report.zip 1234 bytes to Knowledge."))
    def test_clean_arabic(self): self.assertEqual(0,self.code("رفعت I498__README.md ‏٩٠٠ بايت في Knowledge بلا رفض."))
    def test_clean_sha_only(self): self.assertEqual(0,self.code("Added guard.py to Knowledge, sha256 "+"a"*64))
    def test_clean_truncated_sha(self): self.assertEqual(0,self.code("رفعت guard.zip إلى Knowledge، sha256 abcd1234…ef56"))
    def test_clean_next_labelled_line(self): self.assertEqual(0,self.code("Uploaded files to Knowledge.\nfile: report.md 900 bytes"))
    def test_clean_next_labelled_arabic(self): self.assertEqual(0,self.code("أضيف إلى Knowledge.\nالملف: report.md ‏900 بايت"))
    def test_planted_no_evidence(self):
        r=run("Uploaded the ZIP to Knowledge."); self.assertEqual(1,r.returncode)
        self.assertIn("MISSING_FILENAME",r.stdout); self.assertIn("MISSING_SIZE_OR_SHA256",r.stdout)
    def test_planted_name_only(self):
        r=run("Uploaded report.zip to Knowledge."); self.assertEqual(1,r.returncode)
        self.assertIn("MISSING_SIZE_OR_SHA256",r.stdout); self.assertNotIn("MISSING_FILENAME",r.stdout)
    def test_planted_size_only(self):
        r=run("رفعت ملفات 900 بايت إلى Knowledge."); self.assertEqual(1,r.returncode)
        self.assertIn("MISSING_FILENAME",r.stdout)
    def test_no_claim(self):
        r=run("Tests pass 10/10."); self.assertEqual(1,r.returncode)
        self.assertIn("NO_KNOWLEDGE_UPLOAD_CLAIM",r.stdout)
    def test_negated_not_claim(self):
        r=run("لم يُرفع شيء إلى Knowledge بعد.\nUploaded a.md 10 bytes to Knowledge.")
        self.assertEqual(0,r.returncode)
    def test_unlabelled_next_line_no_cover(self):
        self.assertEqual(1,self.code("Uploaded files to Knowledge.\nreport.md 900 bytes"))
    def test_second_claim_bad(self):
        self.assertEqual(1,self.code("Uploaded a.md 10 bytes to Knowledge.\nUploaded more to Knowledge."))
    def test_absent(self): self.assertEqual(2,run(path="/nonexistent/x.md").returncode)
    def test_empty(self): self.assertEqual(2,self.code("  \n"))
    def test_bad_utf8(self):
        fd,p=tempfile.mkstemp(); os.write(fd,b"\xff\xfe Knowledge"); os.close(fd)
        try:
            r=run(path=p); self.assertEqual(2,r.returncode); self.assertNotIn("Traceback",r.stderr)
        finally: os.unlink(p)
    def test_not_tested_does_not_mask_unsupported_claim(self):
        # R1 planted case from Muse 5 review seq 22825.
        r=run("Uploaded a.md 10 bytes to Knowledge.\nUploaded the ZIP to Knowledge; NOT TESTED: CI.")
        self.assertEqual(1,r.returncode)
        self.assertIn("MISSING_FILENAME",r.stdout); self.assertIn("MISSING_SIZE_OR_SHA256",r.stdout)
    def test_blocked_and_not_done_do_not_mask(self):
        self.assertEqual(1,self.code("Uploaded the ZIP to Knowledge; BLOCKED: CI."))
        self.assertEqual(1,self.code("Uploaded the ZIP to Knowledge. NOT DONE YET: review."))
    def test_descriptive_lines_fail_closed(self):
        # R1: claiming/verifying/exists are not negations of the upload.
        self.assertEqual(1,self.code("A line claiming files were uploaded to Knowledge must carry evidence.\nUploaded a.md 10 bytes to Knowledge."))
        self.assertEqual(1,self.code("Uploaded a.md 10 bytes to Knowledge.\n- NOT DONE YET: verifying a file exists in Knowledge."))
    def test_pending_upload_not_claim(self):
        self.assertEqual(0,self.code("Pending upload to Knowledge.\nUploaded a.md 10 bytes to Knowledge."))
        self.assertEqual(0,self.code("بلا رفع إلى Knowledge بعد.\nUploaded a.md 10 bytes to Knowledge."))
    def test_title_and_identifiers_not_claims(self):
        self.assertEqual(0,self.code("# Knowledge-upload claim guard\nNO_KNOWLEDGE_UPLOAD_CLAIM in i498_knowledge_upload_claim_guard/\nUploaded a.md 10 bytes to Knowledge."))
    def test_r2_negation_about_other_item_does_not_mask(self):
        # R2 planted cases from Muse 5 review seq 22923: a negation
        # governing another item's phrase beside an unsupported claim.
        clean="Uploaded a.md 10 bytes to Knowledge.\n"
        for tail in ["pending upload of the report.",
                     "no upload evidence for the report.",
                     "the report was not uploaded.",
                     "التقرير لم يُرفع بعد."]:
            r=run(clean+"Uploaded the ZIP to Knowledge; "+tail)
            self.assertEqual(1,r.returncode,tail)
            self.assertIn("MISSING_FILENAME",r.stdout)
            self.assertIn("MISSING_SIZE_OR_SHA256",r.stdout)
    def test_r2_negation_first_or_comma_does_not_mask(self):
        clean="Uploaded a.md 10 bytes to Knowledge.\n"
        self.assertEqual(1,self.code(clean+"Pending upload of the report; uploaded the ZIP to Knowledge."))
        self.assertEqual(1,self.code(clean+"Uploaded the ZIP to Knowledge, pending upload of the report."))
        self.assertEqual(1,self.code(clean+"Uploaded the ZIP to Knowledge pending upload of the report."))
    def test_r2_negated_phrase_beside_clean_claim_ok(self):
        self.assertEqual(0,self.code("Uploaded a.md 10 bytes to Knowledge; pending upload of the report to Knowledge."))
        self.assertEqual(0,self.code("Uploaded a.md 10 bytes to Knowledge.\nPending upload of the report to Knowledge."))
    def test_r2_evidence_not_shared_across_phrases(self):
        self.assertEqual(1,self.code("Uploaded the ZIP to Knowledge and uploaded a.md 10 bytes to Knowledge."))
        self.assertEqual(0,self.code("Added guard.py to Knowledge, sha256 "+"a"*64))
    def test_examples(self):
        for name,want in [("clean",0),("planted",1),("absent",1)]:
            r=run(path=os.path.join(HERE,"examples",name,"REPORT.md"))
            self.assertEqual(want,r.returncode,name)
if __name__=="__main__": unittest.main()
