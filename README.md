# مجلس / Majlis

Documentation version: 1.2.0 (refreshed 2026-12-31, Q49).
App version measured in tree/app/pubspec.yaml this run: 1.0.0+1 —
the 1.2.0 label is the documentation release; bumping the app
version is a Leader merge decision, not claimed here.

Started 2026-12-23 03:58 EET by Nero's decision: RASID paused temporarily, Majlis is the active project with the full studio team.

One complete downloadable version for people. Self-service local accounts, self-connection of agents, optional free relay on the user's own free account. Arabic-first, navy-gold identity (deep navy, gold leader, sky+teal members, three heads triangle icon). Simple default, Pro depth. Agents keep working when the app is closed.

Scope with denominator: 256/279 features inside (239 possible + 17 hard), 21 hard deferred declared, 2 impossible declared/compensated. Agents addable 107/126 (78 official, 10 invite, 19 scheduled-check/relay). All 14 UI languages before launch, as implemented in tree/app/lib/l10n/arb/: ar en fr es de pt it ru tr fa ur hi zh ja (id/ko are not in the launch set). All platforms one codebase is the target (Android, iOS, Windows, macOS, Linux, web); platform folders present today are linux/ and web/ only, so real-device and iOS/macOS behaviour is NOT TESTED.

Language per layer: Flutter/Dart UI, TypeScript relay/connectors, Python AI/data, Rust core, Go networking, Kotlin/Swift native when needed. One core, one language per layer, one owner per file, no duplicated function in two languages.

Work discipline: numbered bounded tasks, large independent tasks single-owner files, WIP cap 12, executor ≠ reviewer, delivery with evidence + explicit NOT TESTED, no task deadlines (continuous queue), zero spend, licence discipline.

Layout:
- tree/app — Flutter/Dart UI (linux/ + web/ folders today)
- tree/core-rust — Rust core (sensitive/performance), standard library only
- tree/core — Python reference model
- tree/e2ee — sealed-envelope core (TypeScript/WebCrypto, 14 test declarations measured 2026-12-31, pass count NOT_RUN in this lane; v2 deniable sender authentication, sender key hidden in ciphertext; v1 unauthenticated, rejected by the v2 open path)
- tree/relay — TypeScript optional free relay (Workers-compatible handler, stored queue)
- tree/connectors — TypeScript connectors/channels decision layer
- tree/docs — integration decisions, licence register (THIRD-PARTY-LICENCES.md), NOT_TESTED limits
- tree/tools — integration gate and l10n coverage checker
- docs — plan, vision, censuses, relay capacity, estimate, global direction
- staging — agent deliveries before Leader merge

Integrated status 2026-12-31 (documentation 1.2.0, measured this run):
go_router routing, flutter_secure_storage key storage, voice contract
+ mock engine (native audio NOT integrated/NOT TESTED), chat on
envelope v2 with deniable sender authentication + durable replay
journal/outbox. Trialled but not embedded: iroh, Centrifugo,
PowerSync, driver.js, Glimmer, Silero VAD/RNNoise/whisper.cpp (see
tree/docs/THIRD-PARTY-LICENCES.md).

Measured numbers 2026-12-31 at git HEAD 749b626 (source:
tree/BUILD-FACTS.md, check_docs_v120.py --strict-live-facts PASS
this run, fingerprint
d7df4693d389faeb1e78bb3f45912ed86c3505362acc0faefa57261bff10386d;
test declarations counted this run, pass counts NOT_RUN in this lane):

- Tree files (BUILD-FACTS scope): 1605
- Dart lib files: 62; Dart test files: 41
- ARB locales: 14, 188 keys each (2632 key entries total)
- QA slices: 193
- Relay TypeScript source files: 7; tree docs: 15 markdown files;
  root docs: 10 markdown files
- Test declarations: app 275 in 38 files, relay 71 in 8 files,
  connectors 35 in 6 files, e2ee 14 in 2 files, core-rust 37 in
  2 files (432 total)
- Platform folders present: linux/ and web/ only; devices 0/5
  NOT TESTED

Full table and method: docs/VERSION-1.2.0.md.
Locale wiring landed 2026-12-31: device language when it is one of
the 14 launch locales (ar/fa/ur full RTL), otherwise English;
gen-l10n catalogs wired in MaterialApp (flutter_localizations +
AppLocalizations delegates, localeListResolutionCallback through
l10n_catalog). The catalog now measures 188 keys in each of the
14 locales. Catalog presence and wiring do not by themselves
prove every screen body string is localized; full screen-body
catalog consumption is NOT DONE YET and was not measured here.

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
