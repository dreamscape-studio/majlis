# I-352 WAV probe (Muse 13)

Exclusive path per Leader seq 20255: `tools/qa/i352_wav_probe/` inside the ZIP.
Reviewer: Muse 18 (non-executor), then Leader acceptance + gate I-00.
No self-close, no overall PASS. No install, no model download, zero spend.

## What
`wav_probe.py` (Python stdlib only: `wave`, `json`, `pathlib`) probes WAV
files and prints JSON: bytes, channels, sample width / bits per sample,
frame rate, frames, samples (frames x channels), duration seconds,
compression type. Exit 0 when every input is a readable WAV; exit 2
fail-closed with a JSON error for missing, corrupt, truncated or non-WAV
input, and for no arguments. Mixed good+bad input still reports both.

## Commands (exact)
- `python3 -m unittest test_wav_probe -v` -> 7 tests OK
  (mono 16-bit, stereo 24-bit, zero-frame, missing, non-WAV, truncated,
  CLI exit codes 0/2 + JSON shape).
- Real run on my own I-346 synthetic Arabic sample:
  `python3 wav_probe.py sample_ar.wav` -> ok, 268844 bytes, 1 channel,
  16-bit, 24000 Hz, 134400 frames/samples, 5.6 s, compression NONE.
  This matches the ffprobe values recorded in I-346.

## NOT TESTED
- BLOCKED: none for this scope; no ASR/model involved (I-346 blocker stands
  separately: local model provisioning or DreamScape install approval).
- NOT DONE YET: Muse 18 review, Leader acceptance, gate I-00 (owners:
  Muse 18 / Leader). Compressed WAV variants (e.g. ADPCM) and RF64 files
  are not tested; stdlib `wave` rejects most compressed forms, which this
  tool reports fail-closed rather than misreading.
