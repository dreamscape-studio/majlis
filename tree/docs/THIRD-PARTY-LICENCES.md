# Third-party licence register

Majlis is dual-licensed (decided 2026-12-30): AGPL-3.0 for the open
source edition (see `LICENSE` at the repository root) plus a separate
commercial licence from DreamScape Studio; contributions are accepted
under the CLA in `CONTRIBUTING.md`. Only GPL/AGPL-compatible licences
may be added as dependencies in the shipped tree, and every addition
is recorded here with version, licence, and where it is used; anything
else needs maintainer approval first. Nothing here is legal advice;
licence files in each package are the source of truth and were read at
adoption time.

## Embedded dependencies

| Package | Version | Licence | Used by | Adopted |
| --- | --- | --- | --- | --- |
| flutter_secure_storage (+ platform packages) | 11.2.0 | BSD-3-Clause (© 2017 German Saprykin) | `app/lib/features/security/` device key storage | 2026-12-26 |
| go_router | 18.2.1 | BSD-3-Clause (Flutter Authors) | `app/lib/features/routing/` declarative routing, Simple/Pro guard | 2026-12-27 |
| material_ui | 1.14.0 (resolved; pubspec ^1.1.0) | BSD-3-Clause (Flutter Authors) | Declared direct dependency in `app/pubspec.yaml`; no import in `app/lib` or `app/test` as of the 2026-12-27 audit — remove or use deliberately | scaffold |
| cupertino_icons | 1.0.9 (resolved; pubspec ^1.0.8) | MIT (© 2016 Vladimir Kharlampidi) | Declared direct dependency in `app/pubspec.yaml`; no import in `app/lib` or `app/test` as of the 2026-12-27 audit | scaffold |

Dev-only dependencies (not shipped in the app): flutter_lints 6.0.0
(BSD-3-Clause, Flutter Authors), typescript 5.9.3 (Apache-2.0), and
@types/node 24.19.5 (MIT) — recorded 2026-12-27 after an audit found
them missing from this register. Licence texts were read from the
resolved packages in the local pub/npm caches.

Note: `core-rust/Cargo.toml` carries `license = "AGPL-3.0-only"`
package metadata, matching the open-source side of the decided dual
licence. That metadata alone is not Nero's licence decision in full:
the commercial licence and the CLA (see top of this file) are the
other half of the decision and are not expressed in Cargo metadata.

The E2EE sealed envelope (`e2ee/src/envelope.ts`, 2026-12-27) adds
**no dependency**: it uses only platform WebCrypto (X25519, HKDF,
AES-GCM) from the Node/browser standard library. See
E2EE-ENVELOPE.md.

Transitive packages resolved by `flutter pub get` keep their own
licences; the full resolved set is in `app/pubspec.lock`. Before any
public release, generate the in-app licence page from the lockfile and
re-check this register against it.

## Trialled, not yet embedded

| Candidate | Version trialled | Licence | Status |
| --- | --- | --- | --- |
| iroh (n0-computer) | 1.7.0 crate | MIT OR Apache-2.0 | Design adopted, code queued — see E2EE-TRANSPORT-IROH.md |
| centrifugo + centrifuge-dart | server 6.8.1, Dart SDK 0.21.0 | Apache-2.0 / MIT | Relay option, not adopted yet — see RELAY-CENTRIFUGO.md |
| powersync (Dart) + powersync-service | Dart 2.6.5 | Apache-2.0 | Queued, needs backend decision — see OFFLINE-SYNC-POWERSYNC.md |
| driver.js | 1.14.0 | MIT (© Kamran Ahmed) | Web-only onboarding option — see ONBOARDING.md |
| Muse Glimmer 1.5 weights | 30B, 2026-12-18 release | Apache-2.0 (Meta) | Optional desktop agent brain — see LOCAL-MODEL-GLIMMER.md |
| Silero VAD (snakers4/silero-vad) | not pinned yet | MIT | Voice design adopted, app contract + mock only — see VOICE-PATH.md |
| RNNoise (xiph/rnnoise) | not pinned yet | BSD-3-Clause | Voice design adopted, not embedded — see VOICE-PATH.md |
| whisper.cpp (ggml-org) | not pinned yet | MIT | Voice design adopted, not embedded — see VOICE-PATH.md |

## Design references only (no code taken)

| Project | Licence | What Majlis takes from it |
| --- | --- | --- |
| yetone/alma | MIT (bundled third-party code keeps its own licences) | Comparator: agent harness + E2EE relay shape — see COMPARATORS-ALMA-ORCA.md |
| stablyai/orca | MIT | Comparator: outbound-only relay, worktree isolation — see COMPARATORS-ALMA-ORCA.md |
