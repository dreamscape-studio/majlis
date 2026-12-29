# E2EE transport decision: iroh (design adopted, code queued)

Date: 2026-12-26. Status: design adopted; embedding queued behind a
transport slice in core-rust. Nothing added to the tree's Rust core yet
(it is standard-library-only today; that invariant changes only in a
dedicated slice with its own gate).
Source candidate: scout queue 2026-12-26 16:20 (E2EE transport trial
priority; rust-libp2p was the alternative — iroh wins on dial-by-key
simplicity).

## What it is

iroh (n0-computer/iroh, MIT OR Apache-2.0) is a Rust networking
library built on QUIC: you dial a peer by its public key
(`EndpointId`), it hole-punches a direct connection when possible and
falls back to relay servers when not. Connections are authenticated
and encrypted by QUIC/TLS; streams are multiplexed without
head-of-line blocking. Companion crates cover blobs (content-addressed
transfer), gossip (pub/sub), and docs (eventually-consistent KV).

## Why it fits Majlis

- Identity = keypair. A Majlis device/agent already has an identity
  key (stored via docs/KEY-STORAGE.md); iroh makes that key the
  address, so pairing is exchanging a public key (QR/link), not
  creating accounts.
- Relay sees ciphertext only, and relays are replaceable: the
  `presets::Minimal` builder runs with no relay and no address lookup,
  and `RelayMode::Custom` points at a relay the user hosts. Majlis
  must never depend on n0's public relays by default.
- ALPN strings version our protocols (`majlis/chat/0`, …) and the
  Router dispatches per protocol — clean growth path.
- MIT OR Apache-2.0 keeps every Majlis licence option open.

## Trial evidence (2026-12-26, staging outside the tree)

Staging project preserved at `~/workspace/majlis/staging/lane-a/iroh_trial/`
(original trial code: two endpoints, Minimal preset = relay disabled,
no lookup, echo handler over a `majlis/trial/0` ALPN).

- `cargo fetch` + build against iroh 1.7.0 (rustc 1.100.1, crate needs
  1.91+): compiled clean. First attempt failed on environment, not
  code: /tmp is a 512 MB tmpfs and filled during the release build;
  rebuilt under workspace staging.
- Runtime: both endpoints bind and print ids/addresses, but the QUIC
  connect times out in this VM. Root cause measured: UDP sockets are
  not permitted here (`PermissionError: Operation not permitted` on a
  plain UDP loopback bind), and QUIC needs UDP. TCP loopback works
  (Centrifugo trial). So: compile PASS, connect NOT TESTED in this
  environment — needs a machine where UDP is allowed, then a real
  two-device test (phone + desktop, different networks, relay
  fallback via a self-hosted iroh-relay).

## Queued behind

1. Transport slice design: which ALPNs, envelope format, how iroh
   streams map to the existing relay queue semantics.
2. Flutter binding path (iroh-ffi) evaluation for the app side.
3. UDP-capable test environment + self-hosted relay trial.
