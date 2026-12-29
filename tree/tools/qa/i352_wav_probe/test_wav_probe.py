import json
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from wav_probe import probe  # noqa: E402


def make_wav(path, channels=1, width=2, rate=8000, frames=800):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(width)
        w.setframerate(rate)
        frame = b"\x00" * (width * channels)
        w.writeframes(frame * frames)


class WavProbeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_mono_16bit(self):
        p = self.dir / "mono.wav"; make_wav(p, 1, 2, 8000, 800)
        r = probe(p)
        self.assertTrue(r["ok"]); self.assertEqual(r["channels"], 1)
        self.assertEqual(r["bits_per_sample"], 16)
        self.assertEqual(r["frame_rate_hz"], 8000)
        self.assertEqual(r["frames"], 800); self.assertEqual(r["samples"], 800)
        self.assertEqual(r["duration_seconds"], 0.1)

    def test_stereo_24bit(self):
        p = self.dir / "stereo.wav"; make_wav(p, 2, 3, 44100, 4410)
        r = probe(p)
        self.assertTrue(r["ok"]); self.assertEqual(r["channels"], 2)
        self.assertEqual(r["bits_per_sample"], 24)
        self.assertEqual(r["samples"], 8820)
        self.assertEqual(r["duration_seconds"], 0.1)

    def test_empty_wav_zero_frames(self):
        p = self.dir / "empty.wav"; make_wav(p, 1, 2, 16000, 0)
        r = probe(p)
        self.assertTrue(r["ok"]); self.assertEqual(r["frames"], 0)
        self.assertEqual(r["duration_seconds"], 0.0)

    def test_missing_file_fail_closed(self):
        r = probe(self.dir / "nope.wav")
        self.assertFalse(r["ok"]); self.assertIn("error", r)

    def test_non_wav_fail_closed(self):
        p = self.dir / "bad.wav"; p.write_bytes(b"not a wav file at all........")
        r = probe(p)
        self.assertFalse(r["ok"])

    def test_truncated_wav_fail_closed(self):
        p = self.dir / "trunc.wav"; make_wav(p)
        data = p.read_bytes(); p.write_bytes(data[:20])
        r = probe(p)
        self.assertFalse(r["ok"])

    def test_cli_exit_codes_and_json(self):
        good = self.dir / "good.wav"; make_wav(good)
        bad = self.dir / "bad2.wav"; bad.write_bytes(b"junk")
        ok = subprocess.run([sys.executable, str(HERE / "wav_probe.py"), str(good)],
                            capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0)
        self.assertTrue(json.loads(ok.stdout)["ok"])
        mixed = subprocess.run([sys.executable, str(HERE / "wav_probe.py"), str(good), str(bad)],
                               capture_output=True, text=True)
        self.assertEqual(mixed.returncode, 2)
        payload = json.loads(mixed.stdout)
        self.assertFalse(payload["ok"]); self.assertEqual(len(payload["results"]), 2)
        usage = subprocess.run([sys.executable, str(HERE / "wav_probe.py")],
                               capture_output=True, text=True)
        self.assertEqual(usage.returncode, 2)


if __name__ == "__main__":
    unittest.main()
