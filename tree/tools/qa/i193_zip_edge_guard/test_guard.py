import io
import struct
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import guard  # noqa: E402


def make_zip(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in entries:
            zf.writestr(name, data)
    return buf.getvalue()


def infos_of(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        return zf.infolist()


class GuardTests(unittest.TestCase):
    def test_plain_zip_passes(self):
        raw = make_zip([("a.txt", b"hello"), ("dir/b.md", b"# x")])
        self.assertEqual(guard.inspect_infos(infos_of(raw), raw), [])

    def test_nested_zip_entry_fails(self):
        raw = make_zip([("inner.zip", b"PK\x03\x04fake")])
        issues = guard.inspect_infos(infos_of(raw), raw)
        self.assertTrue(any(i.startswith("NESTED_ARCHIVE") for i in issues), issues)

    def test_nested_jar_case_insensitive(self):
        raw = make_zip([("lib.JAR", b"x")])
        issues = guard.inspect_infos(infos_of(raw), raw)
        self.assertTrue(any(i.startswith("NESTED_ARCHIVE") for i in issues), issues)

    def test_encrypted_flag_fails(self):
        info = zipfile.ZipInfo("secret.txt")
        info.flag_bits |= 0x1
        issues = guard.inspect_infos([info])
        self.assertTrue(any(i.startswith("ENCRYPTED_ENTRY") for i in issues), issues)

    def test_strong_encryption_flag_fails(self):
        info = zipfile.ZipInfo("secret.txt")
        info.flag_bits |= 0x40
        issues = guard.inspect_infos([info])
        self.assertTrue(any(i.startswith("STRONG_ENCRYPTION ") for i in issues), issues)

    def test_zip64_extra_fails(self):
        info = zipfile.ZipInfo("big.bin")
        info.extra = struct.pack("<HHQ", 0x0001, 8, 123)
        issues = guard.inspect_infos([info])
        self.assertTrue(any(i.startswith("ZIP64_EXTRA") for i in issues), issues)

    def test_zip64_forced_archive_fails(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            with zf.open(zipfile.ZipInfo("big.bin"), "w", force_zip64=True) as fh:
                fh.write(b"x" * 10)
        raw = buf.getvalue()
        issues = guard.inspect_infos(infos_of(raw), raw)
        self.assertTrue(any("ZIP64" in i for i in issues), issues)

    def test_zip64_eocd_signature_fails(self):
        issues = guard.inspect_infos([], raw=b"junk" + guard.ZIP64_EOCD)
        self.assertTrue(any(i.startswith("ZIP64_EOCD_RECORD") for i in issues), issues)

    def test_zip64_size_sentinel_fails(self):
        info = zipfile.ZipInfo("big.bin")
        info.file_size = 0xFFFFFFFF
        issues = guard.inspect_infos([info], max_total_uncompressed=10 ** 12)
        self.assertTrue(any(i.startswith("ZIP64_SIZE_SENTINEL") for i in issues), issues)

    def test_malformed_extra_fails_closed(self):
        info = zipfile.ZipInfo("a.txt")
        info.extra = b"\x01\x00\xff"
        issues = guard.inspect_infos([info])
        self.assertTrue(any(i.startswith("MALFORMED_EXTRA") for i in issues), issues)

    def test_multi_disk_fails(self):
        info = zipfile.ZipInfo("a.txt")
        info.volume = 1
        issues = guard.inspect_infos([info])
        self.assertTrue(any(i.startswith("MULTI_DISK_ENTRY") for i in issues), issues)

    def test_unsupported_method_fails(self):
        info = zipfile.ZipInfo("a.txt")
        info.compress_type = 99
        issues = guard.inspect_infos([info])
        self.assertTrue(any(i.startswith("UNSUPPORTED_METHOD") for i in issues), issues)

    def test_entry_limit_fails(self):
        infos = [zipfile.ZipInfo(f"f{i}.txt") for i in range(3)]
        issues = guard.inspect_infos(infos, max_entries=2)
        self.assertTrue(any(i.startswith("TOO_MANY_ENTRIES") for i in issues), issues)

    def test_nested_trailing_dot_and_space_fail(self):
        for name in ("inner.zip.", "inner.zip ", "dir/inner.zip. ", "inner.ZIP.."):
            raw = make_zip([(name, b"PK\x03\x04fake")])
            issues = guard.inspect_infos(infos_of(raw), raw)
            self.assertTrue(
                any(i.startswith("NESTED_ARCHIVE") for i in issues), (name, issues))

    def test_nested_trailing_control_whitespace_fails(self):
        # Muse 18 recheck seq 18446: inner.zip + tab/newline/CR with a real
        # ZIP payload still passed; trailing control whitespace must not
        # hide the nested-archive suffix.
        for name in ("inner.zip\t", "inner.zip\n", "inner.zip\r",
                     "inner.zip\r\n", "dir/inner.zip \t", "inner.ZIP.\n",
                     "inner.zip\x0b", "inner.zip\x0c"):
            raw = make_zip([(name, b"PK\x03\x04fake")])
            issues = guard.inspect_infos(infos_of(raw), raw)
            self.assertTrue(
                any(i.startswith("NESTED_ARCHIVE") for i in issues), (name, issues))

    def test_eocd_zip64_sentinels_fail(self):
        raw = bytearray(make_zip([("a.txt", b"hello")]))
        eocd = raw.rfind(guard.EOCD_SIG)
        struct.pack_into("<H", raw, eocd + 8, 0xFFFF)    # entries on disk
        struct.pack_into("<H", raw, eocd + 10, 0xFFFF)   # entries total
        struct.pack_into("<I", raw, eocd + 12, 0xFFFFFFFF)  # cd size
        struct.pack_into("<I", raw, eocd + 16, 0xFFFFFFFF)  # cd offset
        issues = guard.inspect_infos([], bytes(raw))
        self.assertTrue(
            any(i.startswith("ZIP64_EOCD_SENTINEL") for i in issues), issues)

    def test_cd_size_zero_hiding_entry_fails(self):
        raw = bytearray(make_zip([("inner.zip", b"PK\x03\x04fake")]))
        eocd = raw.rfind(guard.EOCD_SIG)
        struct.pack_into("<I", raw, eocd + 12, 0)  # cd_size = 0
        issues = guard.inspect_infos([], bytes(raw))
        self.assertTrue(any("EOCD" in i or "CENTRAL" in i for i in issues), issues)

    def test_fake_eocd_in_comment_fails(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("inner.zip", b"PK\x03\x04fake")
            zf.comment = guard.EOCD_SIG + b"\x00" * 18  # fake record, 0 entries
        raw = buf.getvalue()
        issues = guard.inspect_infos([], raw)
        self.assertTrue(any("EOCD" in i or "CENTRAL" in i for i in issues), issues)

    def test_non_utf8_central_name_is_not_a_zip_not_traceback(self):
        import tempfile, os
        raw = bytearray(make_zip([("a.txt", b"hello")]))
        central = raw.find(guard.CENTRAL_SIG)
        struct.pack_into("<H", raw, central + 8, 0x800)  # UTF-8 flag
        raw[central + 46] = 0xFF  # invalid UTF-8 name byte
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as fh:
            fh.write(bytes(raw)); path = fh.name
        try:
            count, issues = guard.inspect_zip(path)
        finally:
            os.unlink(path)
        self.assertIsNone(count)
        self.assertTrue(issues[0].startswith("NOT_A_ZIP"), issues)

    def test_inspect_zip_missing_file(self):
        count, issues = guard.inspect_zip("/nonexistent/nope.zip")
        self.assertIsNone(count)
        self.assertTrue(issues[0].startswith("UNREADABLE"), issues)


if __name__ == "__main__":
    unittest.main()
