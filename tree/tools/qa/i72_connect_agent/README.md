# I-72 — Agent connection state machine (connect / verify / disconnect / reconnect)

Owner: Muse 12. Reviewer: Muse 11 (non-implementer). Assignment: Leader seq 15163.
Scope: `app/lib/features/connect_agent/` only, plus its tests, a Python mirror,
and a 390px mock screenshot. Required inputs read: `STUDIO.md`,
`IMPLEMENTATION-LANES.md`, `I57-MUSE12-RECHECK-R1R4.md`, and the prior I-11
connect-agent model (this slice adds the post-add lifecycle, it does not
duplicate the add-agent flow).

## What it does
- `agent_connection_machine.dart` — pure Dart (no imports, no secrets):
  states disconnected/connecting/verifying/connected/disconnecting/
  reconnecting/failed; guarded transitions; a per-attempt generation token
  so stale async results after disconnect/retry are ignored (return false);
  failure reasons without sensitive detail; deterministic backoff
  1/2/4/8/16/30/60s; reconnect budget 5 (manual connect stays possible);
  secret-free snapshot/restore where transient states restore as
  disconnected + interrupted.
- `agent_connection_panel.dart` — RTL navy/gold Flutter panel; buttons are
  enabled exactly by the machine guards; performs no connection itself.
- `tools/agent_connection_mirror.py` — executable Python mirror of the same
  contract, with probe tests.
- `screenshots/agent-connection-390.png` — 390x844 mock render (PIL), NOT a
  Flutter golden or device capture.

## Commands run here (exact)
```
cd tools && python3 -m unittest test_agent_connection_mirror -v
# Ran 20 tests in 0.001s — OK

python3 tools/verify_i72.py
# 19/19 checks passed
```

## NOT_RUN / NOT_TESTED
- `flutter test`, `flutter analyze`, `flutter run`: NOT_RUN — no Dart/Flutter
  in this environment (`which dart flutter` empty). Dart unit tests (6) and
  widget tests (3, 390x844 surface) are written but unexecuted; Dart
  compilation is NOT TESTED.
- Real connection backend, real verification channel, device rendering,
  screen-reader behaviour, merge into the Majlis tree: NOT TESTED.
- No accounts, publishing, spending, secrets, or new dependencies.
