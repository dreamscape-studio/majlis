# Majlis toolchain lanes — built and tested 2026-12-23 (Leader)

> Historical 2026-12-23 record: the scaffold files named below
> (tree/relay/src/relay.ts, tree/connectors/src/connector.ts) were
> superseded and removed at later integrations, and the 2/2, 5/5,
> 1/1 counts are that day's scaffold evidence, not current suite
> counts (app 98/98, E2EE envelope 8/8 as of 2026-12-27).
Decision: DreamScape 2026-12-23 07:59 EET, run first three free lanes, move from specs to implementation. Zero spend. Installs under ~/workspace/majlis/toolchains (persist), sequenced for RAM.

## 1 TypeScript lane (relay + connectors)
- Node v24.22.1, TypeScript 5.9.3 (Apache-2.0), @types/node (MIT), local npm install in tree/.
- Scaffold: tree/relay/src/relay.ts (stored-message queue, drains per recipient), tree/connectors/src/connector.ts (C6 containment: owner-only never delegates).
- Evidence: tsc --noEmit clean; node --test 2/2 pass.

## 2 Rust lane (sensitive core)
- rustup minimal stable under toolchains/, rustc 1.100.1, cargo 1.100.1 (MIT OR Apache-2.0).
- Port: tree/core-rust/src/lib.rs mirrors Python reference contract (executor!=reviewer, WIP cap, evidence+NOT TESTED, no double closure, busy never absent, owner-only).
- Evidence: cargo test 5/5 pass, same 5 as Python.

## 3 Flutter/Dart lane (UI all platforms)
- Flutter 3.50.4 stable, Dart 3.14.4 (BSD-3-Clause), git clone under toolchains/flutter. Note: TAR_OPTIONS=--no-same-owner needed for artifact extraction here.
- Scaffold: tree/app (web+linux), lib/main.dart navy #0A1628 / gold #D4AF37 / sky / teal, Arabic RTL team home (القائد شغال، مشغول بمهمة، منتظر).
- Evidence: flutter test 1/1 pass; flutter build web --release built build/web, main.dart.js 2.1 MB. flutter analyze: 1 info (material.dart deprecated in this future SDK), no errors.

## NOT TESTED
- Swift/iOS/macOS: cannot build on this Linux machine; Mac/CI route decision before any claim.
- Go and Kotlin lanes deferred until their layers start.
- Real devices, real relay provider, real connectors: NOT TESTED.
