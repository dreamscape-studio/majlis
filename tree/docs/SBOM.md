# Majlis shipped SBOM

Generated 2026-12-31T17:00:12Z from the final tree only (SBOM inputs clean vs git HEAD `b22e83f10f30ecb8f6aa2d1716df7be87576e590`); inputs unmodified. Shipped = pub packages reachable from `majlis_app` direct-main roots in `app/.dart_tool/package_graph.json` (validated: graph set == `pubspec.lock` set + root), plus first-party components. Versions and SHA-256 are copied from the current `app/pubspec.lock`; licences only where the final tree states them (`docs/THIRD-PARTY-LICENCES.md`), otherwise `NOASSERTION`.

SDK constraints in lock: `{"dart": ">=3.14.4 <4.0.0", "flutter": ">=3.47.0"}`.

## Shipped pub packages (53)

| Package | Version | Kind | Licence (in-tree) | SHA-256 (pubspec.lock) |
| --- | --- | --- | --- | --- |
| args | 2.7.0 | transitive | NOASSERTION | d0481093c50b1da8910eb0bb301626d4d8eb7284aa739614d2b394ee09e3ea04 |
| characters | 1.4.1 | transitive | NOASSERTION | faf38497bda5ead2a8c7615f4f7939df04333478bf32e4173fcb06d428b5716b |
| cli_util | 0.6.2 | transitive | NOASSERTION | d074d976edc0137e8730a064b22c8e5ea25c7ef7dde32bd94ab736934fb815f5 |
| clock | 1.1.3 | transitive | NOASSERTION | e51d50bca3217c9a9fa2b41a30e4a38971133f5f9ec7a3d57bae095007f1d28e |
| code_assets | 2.2.0 | transitive | NOASSERTION | 1ef22a0be3af9370bd9481ac76db114db92bfe75d5ca2b2d7bc911764478a4d9 |
| collection | 1.19.1 | transitive | NOASSERTION | 2f5709ae4d3d59dd8f7cd309b4e023046b57d8a6c82130785d2b0e5868084e76 |
| crypto | 3.0.8 | transitive | NOASSERTION | e3626ae6270383c9e3a549f34c9e4cd26c09ae6a9adaab2bf4737a00340efdc4 |
| cupertino_icons | 1.0.9 | direct main | MIT | 41e005c33bd814be4d3096aff55b1908d419fde52ca656c8c47719ec745873cd |
| cupertino_ui | 1.1.8 | transitive | NOASSERTION | 97e193a476a8aae209594f9378dfffe4912ab9a4fe9616a8caacdcb788a8133f |
| ffi | 2.2.0 | transitive | NOASSERTION | 6d7fd89431262d8f3125e81b50d3847a091d846eafcd4fdb88dd06f36d705a45 |
| ffi_leak_tracker | 0.1.2 | transitive | NOASSERTION | 4093d4ef9ca06ffe2786e73bfb25e22aa92112b9bb4ec941f11e3e6b61489a97 |
| flutter | 0.0.0 | direct main | NOASSERTION | — sdk source; pubspec.lock records no sha256 |
| flutter_localizations | 0.0.0 | direct main | NOASSERTION | — sdk source; pubspec.lock records no sha256 |
| flutter_secure_storage | 11.2.0 | direct main | BSD-3-Clause | d4e1fb6b2cb524868929e78dc0282fa000554b22060fb53789dc481c9fc95bb8 |
| flutter_secure_storage_darwin | 0.4.3 | transitive | NOASSERTION | a031ceac9b070e62ef183cd7f7d1a8798ebde402d5049f0fe6eb3a51bd797a21 |
| flutter_secure_storage_linux | 3.0.3 | transitive | NOASSERTION | caa75bd78f017422912e3a904933113b2428eb79f981ac37acd2dd2a700458ea |
| flutter_secure_storage_platform_interface | 2.1.1 | transitive | NOASSERTION | 64951127f001f546891c86f414972bf49ef2c4c8a4c92c65f5790cc0c9100045 |
| flutter_secure_storage_web | 2.1.1 | transitive | NOASSERTION | 073a62b3aeb866ab4ce795f960413948e51e5a42a9b0c8333b6daf5bb3208a1c |
| flutter_secure_storage_windows | 4.2.2 | transitive | NOASSERTION | 471951813a97006d899db4948acc654a4f28c440083ea08178935ce20b173ec1 |
| flutter_web_plugins | 0.0.0 | transitive | NOASSERTION | — sdk source; pubspec.lock records no sha256 |
| go_router | 18.2.1 | direct main | BSD-3-Clause | e6a22be350fee0b36b17cbb9f786fec804d314b9187149353877a575ef25ef2c |
| hooks | 2.2.0 | transitive | NOASSERTION | eaac480a35ec0814146c2c48d96aaa829e0e44a7662c88ae84c9edf4bc35651f |
| intl | 0.20.3 | transitive | NOASSERTION | 1ca20c894b1717686a2319b8548763d812bc0aabdac580420a44c5178c57a867 |
| jni | 1.3.0 | transitive | NOASSERTION | d8a582a3d24d7445b96497f9b0a02c6b12d58f3d8100135c35f5b0d4a6e8fdc6 |
| jni_flutter | 1.1.1 | transitive | NOASSERTION | fc3c47be79a79e184af17ae14359dd9d2d27cf87d17749f809f86d84cd3d8561 |
| jni_util | 1.0.1 | transitive | NOASSERTION | ed3b9d3bad508b9fe91fcd7bfc8dc0d45c24173ecad2c48a035a2eec1f8b09e1 |
| listen | 1.0.1 | transitive | NOASSERTION | 47501a08016a43fcad79252439d723f50f14f88fa7bfd8a177e0a417e5c9e1f2 |
| logging | 1.3.0 | transitive | NOASSERTION | c8245ada5f1717ed44271ed1c26b8ce85ca3228fd2ffdb75468ab01979309d61 |
| material_color_utilities | 0.13.0 | transitive | NOASSERTION | 9c337007e82b1889149c82ed242ed1cb24a66044e30979c44912381e9be4c48b |
| material_ui | 1.14.0 | direct main | BSD-3-Clause | 78e38fa3f51c5210da9f4880a5ced6104286d03bec9852bc36339f204e80c626 |
| meta | 1.19.0 | transitive | NOASSERTION | 307249ce4ff29d58a18e97f6345f539382eb9c9c29ecda628900f31de0443dd9 |
| objective_c | 9.6.4 | transitive | NOASSERTION | c965d264fd4b0b4dd402dce9d049b70656bf98d3ca108b9bc55d2544ceadbe5e |
| package_config | 3.0.0 | transitive | NOASSERTION | ffcf4cf3d6c0b74ac43708d9f56625506e8a68aa935abe9d267a7330f320eb5d |
| path | 1.9.1 | transitive | NOASSERTION | 75cca69d1490965be98c73ceaea117e8a04dd21217b37b292c9ddbec0d955bc5 |
| path_provider | 2.1.7 | transitive | NOASSERTION | 0c96a414722bb63f2aa059adef62ff675bb019630b02d45813aedd09669fd413 |
| path_provider_android | 2.3.2 | transitive | NOASSERTION | 693fca03a13351f1c019085a36e29f5d94d443c175fd0d09b4ff09549842c4e1 |
| path_provider_foundation | 2.6.1 | transitive | NOASSERTION | 1e1fa79fd9210a9ebda0aa028d002bc12e26aeddedb8df7cc4a0df2f12210359 |
| path_provider_linux | 2.2.3 | transitive | NOASSERTION | ecd7eae0db36b742336cf775faffc863214082b931525500eb28eb7e9fd4f498 |
| path_provider_platform_interface | 2.1.3 | transitive | NOASSERTION | 484838772624c3a4b94f1e44a3e19897fee738f2d5c4ce448443b0417f7c9dda |
| path_provider_windows | 2.3.1 | transitive | NOASSERTION | 55c8a9db8b7ff3c0daac6f1072388de2a5b340a7e3b3ce144bb3948f8a371cf3 |
| platform | 3.2.0 | transitive | NOASSERTION | a36d119c13416516a7b5913fbe8af8531e11633d784c550b2125f76c758524ec |
| plugin_platform_interface | 2.1.8 | transitive | NOASSERTION | 4820fbfdb9478b1ebae27888254d445073732dae3d6ea81f0b7e06d5dedc3f02 |
| pub_semver | 2.2.1 | transitive | NOASSERTION | 261236774e8b1d69cfc6b9eabbc96c40f25e7a2d6b171f3385d4f65d5734fb24 |
| record_use | 1.1.1 | transitive | NOASSERTION | 1cb8564af8d43b464294411db9217f5ec04891c6f22ee2c32d73ae05e88a6bd2 |
| sky_engine | 0.0.0 | transitive | NOASSERTION | — sdk source; pubspec.lock records no sha256 |
| source_span | 1.10.2 | transitive | NOASSERTION | 56a02f1f4cd1a2d96303c0144c93bd6d909eea6bee6bf5a0e0b685edbd4c47ab |
| string_scanner | 1.4.1 | transitive | NOASSERTION | 921cd31725b72fe181906c6a94d987c78e3b98c2e205b397ea399d4054872b43 |
| term_glyph | 1.2.2 | transitive | NOASSERTION | 7f554798625ea768a7518313e58f83891c7f5024f88e46e7182a4558850a4b8e |
| vector_math | 2.4.3 | transitive | NOASSERTION | 92b9910f66ed1057fd4da7b040ae7c74cafacf885bdc81be496928d5049b032d |
| web | 1.1.2 | transitive | NOASSERTION | e119e82ac4795c7925103b7cf3768191f33941b99e7ccffbd6c645201d9f606b |
| win32 | 6.4.0 | transitive | NOASSERTION | a0b93865d5644f11cf6a8c3f6db909f1ec168958b5805f6cc684adea957cd63d |
| xdg_directories | 1.1.0 | transitive | NOASSERTION | 7a3f37b05d989967cdddcbb571f1ea834867ae2faa29725fd085180e0883aa15 |
| yaml | 3.1.4 | transitive | NOASSERTION | f67cdd8e07d3c6329146aaef1ba043542b3134c12489f553ca9a7435d1068aea |

## First-party shipped components (6)

| Component | Version | Source in tree | Note |
| --- | --- | --- | --- |
| majlis_app | 1.0.0+1 | `app/pubspec.yaml` |  |
| majlis-relay | 0.1.0 | `relay/package.json` | zero runtime dependencies (package.json) |
| @majlis/connectors | 0.1.0 | `connectors/package.json` | zero dependencies (package.json) |
| majlis-core | 0.1.0 | `core-rust/Cargo.toml` | zero dependencies (Cargo.toml/Cargo.lock) |
| majlis-e2ee-envelope | unversioned-in-tree | `e2ee/src/envelope.ts` | platform WebCrypto only; no dependency (docs/THIRD-PARTY-LICENCES.md) |
| majlis-core-python | unversioned-in-tree | `core/majlis_core.py` | Python standard library only (dataclasses, enum) |

## Excluded as not shipped (named, not dropped)

- Dev-only pub packages (21): async 2.13.1, boolean_selector 2.1.2, fake_async 1.3.3, file 7.0.1, flutter_driver 0.0.0, flutter_lints 6.0.0, flutter_test 0.0.0, fuchsia_remote_debug_protocol 0.0.0, integration_test 0.0.0, leak_tracker 11.0.2, leak_tracker_flutter_testing 3.0.10, leak_tracker_testing 3.0.2, lints 6.1.0, matcher 0.12.20, process 5.0.6, stack_trace 1.12.2, stream_channel 2.1.4, sync_http 0.3.2, test_api 0.7.14, vm_service 15.4.0, webdriver 3.2.0.
- npm packages (all `dev: true` in `package-lock.json`): @types/node 24.19.5, typescript 5.9.3, undici-types 7.24.6.
- `tools/qa/**`, `docs/`, `evidence/`, tests: not shipped.
- Trialled/not-embedded candidates in `docs/THIRD-PARTY-LICENCES.md` (iroh, centrifugo, powersync, driver.js, Glimmer, Silero, RNNoise, whisper.cpp): not in the tree's dependency closure, excluded.

## Current source hashes (measured at generation)

| Tree file | SHA-256 |
| --- | --- |
| `tree/app/pubspec.yaml` | 7579446fced431a2299e82c3d8fffc48f3bc6fd44eeb12d7b6fddee97205de33 |
| `tree/app/pubspec.lock` | a25bdf8e55c0c51eaff368f2a9d900ffc3450cfd857b8adb9636e5cb5aee734a |
| `tree/app/.dart_tool/package_graph.json` | a7377fa9d1e25d149b789c239f7e4e4208b066f986e6a76a51045dec616f3d7b |
| `tree/package.json` | 5f379b44080ee7190177bedc431eb006cc5bfb510f949568a3e3087209f810f7 |
| `tree/package-lock.json` | d0e28314d7a81779f23d889a1cbdade68874b68c3499725b6297f2baa79cb920 |
| `tree/relay/package.json` | 9b3d6b118fab5661e2bb82e08fa32e31bfc67c6e27c3baf9eda83be48d19c53b |
| `tree/connectors/package.json` | 5fa5ff5dc9ca45203786bb3a101ccc2e7767b7afee59c194d6f8e8b269a41215 |
| `tree/core-rust/Cargo.toml` | 92227f917a40aa9cd616dbac3b48bf6c465199b163bf044b968beee736521639 |
| `tree/core-rust/Cargo.lock` | 4a854451c3b65049b95fde7360a3b825dae4e5c8388a32038ddacac0b88f52c1 |
| `tree/docs/THIRD-PARTY-LICENCES.md` | 922b1a524a6575907d66d9b8dc190d8a396ee61cf7621dcf18bcd8a2bb35391a |
| `tree/BUILD-FACTS.md` | 033437d81815c6b01eb17796830d0a502ccaddcce35d8dfc8d1b7d62b633d68e |

## NOT TESTED / limits

- No build was run; whether every closure package (incl. native/build hooks such as `hooks`, `code_assets`, `objective_c`, `jni`) lands in a given platform binary is NOT TESTED.
- Transitive licences are not stated in the final tree: `NOASSERTION` until read from each package at release time.
- SDK packages (`flutter`, `flutter_localizations`, `flutter_web_plugins`, `sky_engine`) carry version `0.0.0` and no hash in the lock; the SDK constraint above is the pin the tree records.
- `material_ui` / `cupertino_icons` are direct-main (shipped closure) even though the 2026-12-27 in-tree audit found no import.
