# Scout integration Lane A — 2026-12-26

> Update 2026-12-27: this is the dated 2026-12-26 record. Since then
> go_router was adopted with the routing slice (no longer only
> trialled), the voice contract + mock engine landed (native audio
> NOT integrated), the E2EE sealed envelope landed in `e2ee/` (8/8),
> and the app suite is 98/98 (the 76/76 below was that day's count).
> Current embedded-vs-trialled state: THIRD-PARTY-LICENCES.md.

Nero flagged scout candidates collected but not integrated. This lane
picked the strongest immediately-usable Majlis candidates from the
expansion queue, ran isolated staging trials (outside the tree), and
integrated what passed. Licence rule throughout: Majlis's licence is
undecided, so permissive licences only, no copyleft code, no copied
code, zero spend, nothing published.

## Results

| Candidate | Licence | Trial | Outcome |
| --- | --- | --- | --- |
| flutter_secure_storage 11.2.0 | BSD-3-Clause | pub resolve + analyze + in-tree tests | **Integrated as code**: `app/lib/features/security/` + 7 tests; full app suite 76/76. See KEY-STORAGE.md |
| iroh 1.7.0 | MIT OR Apache-2.0 | cargo build clean; connect blocked (UDP not permitted in this VM, measured) | Design adopted, code queued. See E2EE-TRANSPORT-IROH.md |
| centrifugo 6.8.1 + centrifuge-dart 0.21.0 | Apache-2.0 / MIT | checkconfig pass, server ran, publish API returned offset | Relay option ready; adoption waits on hosting decision. See RELAY-CENTRIFUGO.md |
| powersync Dart 2.6.5 | Apache-2.0 | pub resolve + schema analyze clean | Queued: E2EE-envelope decision + backend. See OFFLINE-SYNC-POWERSYNC.md |
| go_router 18.2.1 | BSD-3-Clause | pub resolve + analyze clean | Trial passed; adopt with the routing slice (no dead dependency added) |
| alma / orca | MIT / MIT | README/design study, no code taken | Comparator lessons recorded. See COMPARATORS-ALMA-ORCA.md |
| Muse Glimmer 1.5 (30B) | Apache-2.0 weights | Desk evaluation only; needs 24 GB GPU, none here | Queued as optional desktop brain. See LOCAL-MODEL-GLIMMER.md |
| driver.js 1.14.0 | MIT | npm install + load + API check | Web-only; native Flutter onboarding preferred. See ONBOARDING.md |

Also created: THIRD-PARTY-LICENCES.md, the register every future
dependency must enter.

## Honest limits

- Real-device behaviour (key storage, iroh connect, sync) is NOT
  TESTED: no android/ios folders yet, no UDP in this VM, no GPU.
- Glimmer and driver.js were named by Leader, not present in the
  queue file; their facts come from sources checked 2026-12-26.
- Staging artifacts: /tmp/majlis-lane-a/ (Flutter, Centrifugo,
  driver.js) and ~/workspace/majlis/staging/lane-a/iroh_trial/.
