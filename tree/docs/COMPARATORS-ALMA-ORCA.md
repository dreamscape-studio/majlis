# Comparators: Alma and Orca (design reference only, no code taken)

Date: 2026-12-26. Both are MIT-licensed; Majlis takes ideas, not code.
Source candidates: scout queue 2026-12-26 18:20 (Alma, top comparator);
Orca added by Leader as the second comparator.

## Alma (yetone/alma, MIT)

An agent harness plus GUI client across macOS/Windows/Linux/iPhone/
Android (public 2026-12-24, actively pushed). Shape worth studying:

- One headless backend (`alma-server`: REST + WebSocket, SQLite) that
  desktop and phone clients both talk to; the phone is a remote for
  agents running on the desktop.
- A dedicated end-to-end encrypted relay connects phone to desktop, so
  the relay operator cannot read traffic — the same promise Majlis
  makes, already shipped by a competitor.
- Shared contracts package: locales, thread ledger spec, relay E2E,
  API types, themes — one source of truth every client compiles
  against. Majlis equivalent: keep protocol/types in one place
  (`core-rust` + shared specs) instead of per-platform copies.
- Bundled third-party code keeps its own licences with a notices file;
  Majlis now does the same in THIRD-PARTY-LICENCES.md.
- A `postmortem/` folder of incident write-ups that contributors must
  read before touching an area. Cheap, high-value habit; adopt when
  Majlis has its first real incident.

Differences that keep Majlis distinct: Alma wraps existing coding
agents (Claude Code, Codex, pi) and its own provider-backed agent;
Majlis is Arabic-first, team-shaped (Leader + members), and built for
people connecting their own free agent. Alma proves the relay +
multi-client shape; it does not occupy the Arabic team niche.

## Orca (stablyai/orca, MIT)

A desktop "agent development environment" running many CLI coding
agents in parallel, each in its own git worktree, steerable from a
phone. Ideas worth taking:

- Outbound-only connections: neither desktop nor phone opens an
  inbound port; both dial out to a relay that pairs and splices the
  sessions. The relay never learns the machine's address. This is the
  connectivity posture Majlis should default to when direct
  peer-to-peer (iroh) is unavailable.
- Control plane and data plane in separate relay objects, so a
  flooding client can only reset its own slot. Apply the same
  isolation to Majlis relay channels per device.
- Isolation per agent (worktree per task) so parallel agents cannot
  corrupt each other's files; Majlis lanes already work this way —
  keep it as a product rule, not just a studio habit.
- Agent-agnostic layer over tools the user already has, instead of a
  replacement harness. Matches Majlis connecting the user's own agent.

Differences: Orca assumes paid CLI subscriptions and a developer user;
Majlis must work free, Arabic-first, for non-developers too.

## Actions taken from this comparison

- THIRD-PARTY-LICENCES.md register created (Alma's notices habit).
- Relay docs (RELAY-CENTRIFUGO.md, E2EE-TRANSPORT-IROH.md) record the
  outbound-only, ciphertext-only relay posture both comparators use.
- No code copied from either project.
