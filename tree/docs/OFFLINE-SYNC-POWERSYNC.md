# Offline sync option: PowerSync (trialled, queued)

Date: 2026-12-26. Status: Dart side trial passed; queued behind a
backend decision. Nothing embedded.
Source candidate: scout queue 2026-12-26 13:20 (SQLite offline sync
trial priority for Majlis).

## What it is

PowerSync syncs a local SQLite database with a backend database
(Postgres/MySQL/Mongo) through the PowerSync Service
(powersync-ja/powersync-service, Apache-2.0 since Nov 2026; earlier
FSL versions must not be used). The Flutter/Dart client is `powersync`
2.6.5 (Apache-2.0). The app reads/writes local SQLite and works fully
offline; the service streams row changes down and uploads local writes.

## Fit for Majlis

- Chat/team state is exactly the offline-first shape PowerSync targets:
  messages composed offline, presence and task state converging later.
- Local SQLite keeps Arabic full-text search and history on device.
- Apache-2.0 on both client and service keeps every Majlis licence
  option open.

## Tension with the E2EE design (the real decision)

PowerSync syncs rows the service can read. Majlis content is
end-to-end encrypted, so synced rows would have to be ciphertext
envelopes with metadata-only columns (ids, timestamps, routing) in
clear. That is workable — the service becomes a dumb envelope store —
but it gives up server-side queries over content (fine) and still
leaks metadata shape (same as any relay). The alternative already in
the tree is the `relay/` queue plus local storage, which keeps the
server even dumber.

## Trial evidence (2026-12-26, staging in /tmp)

- `powersync` 2.6.5 resolved in the Flutter staging project and a
  schema declaration (`Schema`/`Table`/`Column.text`) analyzed clean.
- Licence file in the resolved package: Apache-2.0.
- NOT trialled: running powersync-service + a backend database and an
  end-to-end sync. That needs a hosting choice and a throwaway
  Postgres; doing it before the E2EE-envelope question is settled
  would test the wrong shape.

## Queued behind

1. Decision: envelope-rows sync (PowerSync) vs relay queue + local DB.
2. If PowerSync: self-hosted service on user's own account vs hosted.
3. Then: end-to-end staging trial with ciphertext rows only.
