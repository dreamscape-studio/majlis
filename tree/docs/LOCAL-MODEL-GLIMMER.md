# Local model option: Muse Glimmer 1.5 (queued, hardware-gated)

Date: 2026-12-26. Status: evaluated from public sources; not
downloaded, not embedded. Queued as an optional desktop agent brain.
Note: this candidate was named by Leader; it was not in the scout
queue file, so facts below are from the release coverage checked
2026-12-26, not from a local run.

## What it is

Muse Glimmer 1.5 (Meta, released 2026-12-18): a ~30B-parameter dense
multimodal model (text/image/video in), ~1M-token context, weights
under Apache-2.0 including the 4-bit quantized checkpoints and GGUF
builds (~15.7 GB). A separate usage policy sits next to the licence.
Local serving options include Meta's muse-inference (OpenAI-compatible
server on 127.0.0.1:8000, no auth by default — must be wrapped),
llama.cpp, vLLM, and SGLang.

## Hardware reality

A 4-bit build needs roughly a 24 GB GPU or a 32 GB Mac. That excludes
phones and most laptops Majlis users will have. Glimmer is therefore
not the on-device model for the app; it is a candidate brain for a
desktop that hosts an agent the phone talks to (the Alma/Orca shape),
or for a user who already owns suitable hardware.

## Fit for Majlis

- Apache-2.0 weights: commercial use and fine-tuning allowed, no
  revenue gate — compatible with every Majlis licence/business option.
- OpenAI-compatible local endpoint means Majlis's agent connector can
  treat it like any other provider, with data never leaving the desk.
- Arabic quality is UNVERIFIED by us. The queue's Arabic-first local
  candidates (Jais-3 0.9B/3.7B/7B Apache-2.0, ALLaM-7B) remain the
  right first trial for small/offline Arabic; Glimmer would need an
  Arabic evaluation before any recommendation.

## Queued behind

1. A machine with 24 GB+ GPU / 32 GB RAM to trial on (none available
   to this lane; downloading ~16 GB to a VM without a GPU proves
   nothing).
2. Arabic quality check against Jais-3 on Majlis-shaped tasks.
3. Auth wrapper design for the local server before any exposure
   beyond loopback.
