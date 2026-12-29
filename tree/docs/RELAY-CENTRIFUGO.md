# Relay option: Centrifugo (trialled, not adopted yet)

Date: 2026-12-26. Status: trial passed; adoption waits for the relay
hosting decision. Current relay stays `relay/` (Workers-compatible
handler, stored queue, ack/expiry).
Source candidate: scout queue 2026-12-26 17:20 (relay trial priority).

## What it is

Centrifugo (centrifugal/centrifugo, Apache-2.0 core; the paid PRO
edition is excluded) is a self-hosted realtime messaging server:
WebSocket/SSE connections, channels with namespaces, presence, short
history, JWT connection/subscription tokens, and an HTTP publish API.
The Dart client is `centrifuge` 0.21.0 (MIT).

## Fit for Majlis

- The relay only ever carries ciphertext. Centrifugo treats payloads
  as opaque, which matches the E2EE design: publish encrypted envelopes
  to `majlis:<conversation>` channels, presence shows who is online
  without exposing content.
- Namespaces map cleanly to Majlis concepts: one namespace for direct
  chats, one for team rooms, each with its own history size/TTL.
- JWT tokens fit the existing token-check interface in `relay/`; the
  app would mint short-lived connection tokens after pairing.
- Self-hosting on the user's own free/cheap server matches the
  "optional relay on the user's own account" direction. It is a single
  static binary, no database needed at small scale (memory engine).

## Trial evidence (2026-12-26, staging in /tmp)

- Downloaded official release v6.8.1 (linux/amd64, 23.9 MB tarball),
  licence file in the tarball is Apache-2.0.
- Wrote a Majlis-shaped config (JWT HMAC secret, `majlis` namespace
  with presence + 10-message/60s history, HTTP API key, admin off):
  `centrifugo checkconfig` passed.
- Ran the server on 127.0.0.1:18000 and published an opaque payload
  via `POST /api/publish`: returned `{"result":{"offset":1,...}}`.
  Note: `/health` returned 404 in v6.8.1 — health endpoint path must
  be confirmed from v6 docs before wiring monitoring.
- Dart SDK `centrifuge` 0.21.0 resolved and analyzed clean alongside
  the other Flutter candidates in staging.

## Why not adopted today

Adopting means choosing where the relay runs (user's server vs hosted)
and migrating the queue/ack semantics of `relay/` onto channels +
history. That is a hosting/product decision, not a code problem. The
trial proves the option is real whenever the decision is made.
Queued behind: relay hosting decision.
