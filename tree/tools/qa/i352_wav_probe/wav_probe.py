#!/usr/bin/env python3
"""Probe WAV files with the Python standard library only.

Reports channels, sample width, frame rate, frame count, duration and
sample count as JSON. Fail-closed: exit 2 with a JSON error for missing,
corrupt or non-WAV input; exit 0 on success. No installs, no network.
"""
import json
import sys
import wave
from pathlib import Path


def probe(path):
    p = Path(path)
    try:
        size = p.stat().st_size
    except OSError as e:
        return {"file": str(path), "ok": False, "error": f"stat failed: {e.strerror or e}"}
    try:
        with wave.open(str(p), "rb") as w:
            channels = w.getnchannels()
            width = w.getsampwidth()
            rate = w.getframerate()
            frames = w.getnframes()
            comptype = w.getcomptype()
    except (wave.Error, EOFError, OSError) as e:
        return {"file": str(path), "ok": False, "error": f"not a readable WAV: {e}"}
    if channels <= 0 or width <= 0 or rate <= 0 or frames < 0:
        return {"file": str(path), "ok": False,
                "error": f"invalid header: channels={channels} width={width} rate={rate} frames={frames}"}
    return {
        "file": str(path), "ok": True, "bytes": size,
        "channels": channels, "sample_width_bytes": width,
        "bits_per_sample": width * 8, "frame_rate_hz": rate,
        "frames": frames, "samples": frames * channels,
        "duration_seconds": round(frames / rate, 6),
        "compression": comptype,
    }


def main(argv):
    if not argv:
        print(json.dumps({"ok": False, "error": "usage: wav_probe.py FILE.wav [FILE.wav ...]"}))
        return 2
    results = [probe(a) for a in argv]
    print(json.dumps({"ok": all(r["ok"] for r in results), "results": results}, ensure_ascii=False))
    return 0 if all(r["ok"] for r in results) else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
