# مجلس / Majlis

Started 2026-12-23 03:58 EET by Nero's decision: RASID paused temporarily, Majlis is the active project with the full studio team.

One complete downloadable version for people. Self-service local accounts, self-connection of agents, optional free relay on the user's own free account. Arabic-first, navy-gold identity (deep navy, gold leader, sky+teal members, three heads triangle icon). Simple default, Pro depth. Agents keep working when the app is closed.

Scope with denominator: 256/279 features inside (239 possible + 17 hard), 21 hard deferred declared, 2 impossible declared/compensated. Agents addable 107/126 (78 official, 10 invite, 19 scheduled-check/relay). All 14 UI languages before launch, as implemented in tree/app/lib/l10n/arb/: ar en fr es de pt it ru tr fa ur hi zh ja (id/ko are not in the launch set). All platforms one codebase is the target (Android, iOS, Windows, macOS, Linux, web); platform folders present today are linux/ and web/ only, so real-device and iOS/macOS behaviour is NOT TESTED.

Language per layer: Flutter/Dart UI, TypeScript relay/connectors, Python AI/data, Rust core, Go networking, Kotlin/Swift native when needed. One core, one language per layer, one owner per file, no duplicated function in two languages.

Work discipline: numbered bounded tasks, large independent tasks single-owner files, WIP cap 12, executor ≠ reviewer, delivery with evidence + explicit NOT TESTED, no task deadlines (continuous queue), zero spend, licence discipline.

Layout:
- tree/app — Flutter/Dart UI (linux/ + web/ folders today)
- tree/core-rust — Rust core (sensitive/performance), standard library only
- tree/core — Python reference model
- tree/e2ee — sealed-envelope core (TypeScript/WebCrypto, 8/8 tests; no sender authentication or replay protection yet)
- tree/relay — TypeScript optional free relay (Workers-compatible handler, stored queue)
- tree/connectors — TypeScript connectors/channels decision layer
- tree/docs — integration decisions, licence register (THIRD-PARTY-LICENCES.md), NOT_TESTED limits
- tree/tools — integration gate and l10n coverage checker
- docs — plan, vision, censuses, relay capacity, estimate, global direction
- staging — agent deliveries before Leader merge

Integrated status 2026-12-27: go_router routing, flutter_secure_storage key storage, voice contract + mock engine (native audio NOT integrated/NOT TESTED) — app suite 98/98 incl. voice 15/15; E2EE sealed envelope 8/8 in tree/e2ee/. Trialled but not embedded: iroh, Centrifugo, PowerSync, driver.js, Glimmer, Silero VAD/RNNoise/whisper.cpp (see tree/docs/THIRD-PARTY-LICENCES.md).

Open Nero decisions: price/payment route, installer signing/notarisation, publishing + Nour approval, support limits, connector test accounts.

## Licence

Majlis is **dual-licensed** (decided 2026-12-30):

- **Open source — GNU Affero General Public License v3.0 (AGPL-3.0).**
  You may use, study, modify, and redistribute Majlis under the terms in
  [LICENSE](LICENSE). If you run a modified version as a network
  service, the AGPL-3.0 requires you to offer the complete
  corresponding source code of your modified version to its users.
- **Commercial licence.** Organisations that cannot comply with the
  AGPL-3.0 (for example, keeping modifications private while offering
  Majlis as a service) can obtain a separate commercial licence from
  DreamScape Studio. Contact the project through this repository.

Contributions are accepted under a Contributor Licence Agreement (CLA)
that allows DreamScape Studio to offer the project under both licences;
see [CONTRIBUTING.md](CONTRIBUTING.md). Third-party components keep
their own licences, recorded in `tree/docs/THIRD-PARTY-LICENCES.md`.

Asset pipeline: docs/ASSET-PIPELINE-BOB.md (Bob MIT pinned, staging only, showcase 89/89; native exports/Blender bake/engine import NOT TESTED).
