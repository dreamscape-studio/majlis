# tools/integration — staging apply + integration gate (lane I-02, slice 8)

Owner: DreamScape Muse 3 (G1/3). Reviewer: Muse 2 (non-executor).
Standard library only (Python 3.10+); no dependency, font or asset added,
so no source/licence record is needed. Zero spend, no network, no shell.

## What it does

`integration_gate.py` is the tool Leader (I-00) runs on every lane delivery
before merging it into the one Majlis tree:

1. **Stage** the lane ZIP (or directory) into an empty staging directory,
   rejecting absolute paths, `..` traversal, backslash separators, duplicate
   entries, symlink entries, oversized entries and zip-bomb ratios before
   anything is extracted. Windows name rules apply on every host (slice 2):
   drive (`C:/x`, `C:x`) and UNC (`//server/share`) forms, alternate data
   streams (`file.txt:stream`), `< > " | ? *`, reserved device names
   (`CON.txt`, `NUL`, `COM1` ... with any extension/case), components
   ending in a dot or space (Win32 strips them, so the extracted file
   would differ from the manifest name), `.`/empty components, control
   characters and components over 255 characters are all rejected before
   extraction, on Linux too.
2. **Verify** `manifest.json` at the delivery root: lane, owner, reviewer,
   exclusive `allowed_prefixes`, optional `test_command` (argv list only —
   a shell string is rejected), and every file's SHA-256 + byte size.
   Unlisted files, missing files, hash mismatches and paths outside the
   allowed prefixes all FAIL. Unverified code is never executed.
3. **Run the available tests** inside staging: the manifest `test_command`
   if declared, else auto-discovery in that order — Python `unittest`,
   `cargo test --offline --manifest-path <shallowest Cargo.toml>`,
   `npm --offline test --prefix <shallowest usable package.json>`,
   `flutter test --no-pub` run *inside* the shallowest flutter package
   that actually carries `test/` or `integration_test/` `*_test.dart`
   files. Generated/vendor trees (`target/`, `node_modules/`, `build/`,
   `.dart_tool/`, `.venv/` ...) are never mistaken for the delivered
   package. A broken/non-dict `package.json`, empty `scripts.test` and
   npm-init's `Error: no test specified` placeholder mean "no suite
   here", not a crash and not a FAIL; a pure-Dart `pubspec.yaml` (no
   `flutter`) and a flutter package with no delivered tests are likewise
   skipped. Discovered commands are offline by construction. On Windows,
   `.bat`/`.cmd` runner shims (npm, flutter) are started through
   `%COMSPEC% /d /s /c` with quoted argv (CreateProcess cannot start them
   directly), argv containing `%`, `"` or a newline is refused rather
   than reinterpreted by cmd.exe, and a `.ps1`-only shim is refused.
   No suite, no runner or an unstartable runner = `NOT_RUN`, never
   silently upgraded to PASS.
4. **Apply** (optional, `--apply-to TREE`) only after a PASS — or after
   `NOT_RUN` only with the explicit `--allow-not-run-apply`. Apply
   preflights every destination: an existing different file blocks the
   whole apply (nothing partial) unless `--force-overwrite` is given.
   Writes are temp-file + fsync + atomic replace + directory fsync,
   under the durable recovery journal of step 6.
5. **Apply several deliveries in declared order** (`verify-multi`,
   slice 3): every delivery is staged, verified and tested *before*
   anything is written, so one failing lane blocks the whole batch --
   not even the passing first lane is applied. Cross-delivery path
   conflicts are detected before writing: the same path with different
   content, paths differing only in case (they collide on Windows/macOS
   filesystems), and a path delivered as a file that another delivery
   needs as a directory. The same path with identical content is
   applied once and reported as deduped. Destination preflight (step 4)
   runs over the union of all deliveries, including ancestor
   directories that exist as files/symlinks. If any write or the
   post-apply hash check fails, the apply rolls back completely under
   the step-6 journal: overwritten files restored, newly created
   files removed, directories created by the apply removed, unrelated
   files untouched. A rollback that itself cannot restore a path is a
   separate loud `rollback` FAIL naming those paths, never a silent
   partial tree. `NOT_RUN` lanes block the batch unless
   `--allow-not-run-apply` is given, and the overall result then stays
   `NOT_RUN`.
6. **Durable recovery journal, concurrent-change detection, backup
   disk-full fail-safe** (slice 4; single `verify --apply-to` and
   `verify-multi --apply-to` alike). Before the first target write the
   gate writes `<TREE>/.integration-gate-journal/<txid>/journal.json`
   plus a `backup/` snapshot of every file it would overwrite, all
   fsynced (journal state `preparing` before the first backup copy,
   `prepared` once every backup hash is verified, `applying` with the
   applied list updated after each file, `committed` fsynced after
   the post-apply hash check; only then is the journal removed, so a
   successful apply leaves no journal behind). If the process is
   killed mid-apply, the journal remains and
   `integration_gate.py recover TREE` rolls the partial apply back
   exactly — overwritten files restored from the backup, created
   files and directories removed — while a `committed` journal is
   simply cleaned and the applied tree kept, and a `preparing`
   journal (crash before any target write) is cleaned with the tree
   unchanged. A pending journal blocks any new apply until `recover`
   has run. Recovery never guesses: a path whose current hash matches
   neither its pre-apply nor its applied hash was changed
   concurrently, is left untouched, the journal is kept, and recovery
   FAILs naming it; a corrupt/invalid journal likewise FAILs and is
   kept, tree unchanged by recovery. No pending journal is `NOT_RUN`
   (exit 2), never a silent PASS.
   Concurrent modification is detected by capturing every
   destination's pre-apply state (absence, or SHA-256) at preflight
   and re-checking it after the journal is prepared, immediately
   before each file write (ancestor directories turning into
   files/symlinks included), and in the post-apply hash check. A
   target changed by someone else in between aborts the apply: the
   concurrent content is preserved, files already written by this
   apply are rolled back, and the report names the changed path.
   Backup disk-full is fail-safe: free space for the backup snapshot
   + the largest delivered file + the journal is checked before
   anything is written, and any failure while snapshotting backups
   or writing the journal (ENOSPC included) aborts before the first
   target write with nothing written; disk-full during the apply
   itself rolls back the files already written. The journal lives
   inside the target tree (same filesystem), is ignored by manifest
   generation/discovery, and a delivery may not write into it.

7. **Tree-manifest sync** (`sync-tree-manifest`, slice 5): writes a
   deterministic `tree-manifest.json` inventory of the whole merged
   tree — every regular file's path, SHA-256 and byte size, sorted,
   no timestamp — excluding itself, the recovery journal, `.git`,
   `__pycache__` and bytecode. Slice 6 (manifest `version: 2`) also
   records each file's `executable` bit (any of `0o111`) and
   `empty_directories`: every physically empty directory, sorted. A
   directory holding only an empty subdirectory is represented by
   that subdirectory, and one holding only ignored content
   (`__pycache__`, the journal, ...) is not empty and not recorded,
   exactly as its content is not inventoried; the tree root is
   never recorded. The write is atomic (temp + fsync + replace) and
   an unchanged tree is not rewritten. `--check` never writes:
   drift FAILs naming added/removed/changed paths, executable-bit
   changes (`executable_changed`) and empty-directory
   additions/removals (`empty_directories_added` /
   `empty_directories_removed`) as their own kinds, in the detail
   and in the JSON report's `drift`; a missing manifest is
   `NOT_RUN` (exit 2), and a corrupt existing manifest FAILs in
   both modes and is left untouched for explicit removal — never
   silently overwritten. Slice 7 (manifest `version: 3`) also
   records every symlink under `symlinks` as `{path, target}` with
   the target string verbatim — relative, absolute, escaping the
   tree or dangling alike — and `--check` names
   `symlinks_added` / `symlinks_removed` /
   `symlink_target_changed` as their own drift kinds; a path that
   changed kind (file replaced by a symlink, say) is named on both
   sides. Recording is strictly no-follow: a link is read with
   `readlink` only, never descended into, hashed through or
   written through, regular files are hashed through an
   `O_NOFOLLOW` descriptor where the platform has one, and a
   manifest path that is itself a symlink — or that passes through
   a symlinked directory inside the tree — FAILs untouched instead
   of being read or written through a link that may exit the tree
   (a custom manifest path outside the tree stays the operator's
   explicit choice, final-component symlink excepted). The
   recorded target is inventory data only: this tool never
   recreates links, and symlinks in lane deliveries or apply
   destinations are still rejected (steps 1 and 4). Slice 8
   (same manifest `version: 3` -- stability is an inventory
   property, not new recorded data) makes the inventory itself
   stable-or-FAIL: every regular file and symlink carries a
   metadata signature (identity = device+inode, kind/mode, size,
   mtime/ctime in ns, link count; atime excluded because reading
   may move it) compared from first sight through hashing /
   readlink, the bytes actually read are counted against the
   size, and after the walk every recorded signature and symlink
   target, each empty directory's emptiness and each visited
   directory's identity and non-ignored listing are re-verified.
   A file appended to, truncated, overwritten in place (even
   same-size with its mtime restored -- ctime still moves),
   chmodded or replaced by another file or by a symlink while
   hashing, a link retargeted while recording, anything recorded
   changing before the walk ends, an entry appearing in (or
   vanishing from) an already-visited directory, or the tree
   manifest itself changing under the walk FAILs in sync and
   `--check` alike, naming the path as changed during inventory
   with the fields that moved, and nothing is written; re-run
   after writers stop. Detection never follows a link: lstat /
   readlink / listdir and an `O_NOFOLLOW` descriptor only.
   Ignored churn (`__pycache__`, bytecode, the journal) appearing
   during the walk does not fail the inventory, because it makes
   no recorded entry a lie. Version 1 and
   2 manifests stay readable: missing executable flags count as
   not-executable and missing empty-directory / symlink lists as
   empty, so `--check` names exactly that drift and the next sync
   upgrades the manifest to version 3; an unknown version is
   corrupt, never guessed at. Windows-unsafe names (symlink names
   included) and case-only path collisions between any recorded
   paths — file, empty directory or symlink, also against paths
   beneath a case-variant — FAIL the sync, and a pending recovery
   journal blocks sync and check alike: a half-applied tree must
   be recovered first, not inventoried.
8. **Verify all lanes** (`verify-all-lanes`, slice 5): discovers
   every delivery directly under a directory — `*.zip` files and
   directories carrying `manifest.json`, in deterministic name
   order, one level deep (nested deliveries stay an explicit
   `verify-multi` decision so apply order is never a filesystem
   accident); a root that is itself a delivery gates as that one
   delivery, and non-delivery files/directories are ignored. No
   deliveries found FAILs. Two deliveries declaring the same lane id
   FAIL (`lane_uniqueness`) before anything is applied — the same
   lane twice is ambiguous even without path conflicts — while every
   delivery is still gated so the report carries full evidence.
   Otherwise the batch is exactly step 5 (`verify-multi`) over the
   discovered set. `--sync-tree-manifest` inventories the target
   tree (step 7) only after a successful apply; without `--apply-to`
   it FAILs, after a blocked batch it is `NOT_RUN`, and if the sync
   itself fails after files were applied the overall result FAILs
   saying so loudly.

Report checks are `PASS` / `FAIL` / `NOT_RUN`, kept separate. Overall:
any FAIL → FAIL; else any NOT_RUN → NOT_RUN; else PASS.
Exit codes: 0 PASS, 1 FAIL, 2 NOT_RUN, 3 usage/IO error.

## Lane delivery format

ZIP root contains `manifest.json` plus the lane files at their tree paths:

```
manifest.json
tools/integration/integration_gate.py
tools/integration/tests/test_integration_gate.py
tools/integration/README.md
```

Manifest fields: `lane`, `owner`, `reviewer`, `allowed_prefixes`,
optional `test_command` (argv list), `files[]` with `path`, `sha256`,
`bytes`. The manifest does not list itself (a file cannot carry its own
hash); every other file in the ZIP must be listed.

## Exact commands

Build a lane manifest + deterministic ZIP (sorted names, fixed timestamp;
packing the same tree twice gives byte-identical ZIPs):

```sh
python3 tools/integration/integration_gate.py manifest . \
  --lane I-02 --owner "DreamScape Muse 3" --reviewer "Muse 2" \
  --allow tools/integration/ \
  --test-command python3 -m unittest discover -s tools/integration/tests -v
python3 tools/integration/integration_gate.py pack . I02-delivery.zip
```

Verify a delivery (stage + manifest/hash/path checks + run its tests),
write the JSON report, and apply into a tree only on PASS:

```sh
python3 tools/integration/integration_gate.py verify I02-delivery.zip \
  --report gate-report.json
python3 tools/integration/integration_gate.py verify I02-delivery.zip \
  --apply-to /path/to/majlis-tree
```

Gate several deliveries and apply them in the declared order (nothing
is written unless every delivery passes and no path conflicts exist; a
mid-apply failure rolls the tree back):

```sh
python3 tools/integration/integration_gate.py verify-multi \
  I01-delivery.zip I02-delivery.zip I03-delivery.zip \
  --apply-to /path/to/majlis-tree --report multi-report.json
```

Recover a tree whose apply was interrupted (process kill, crash)
mid-write — rolls the partial apply back from the durable journal, or
cleans a committed/preparing journal; exit 0 PASS, 1 FAIL (journal
kept, paths named), 2 NOT_RUN (no pending journal):

```sh
python3 tools/integration/integration_gate.py recover /path/to/majlis-tree \
  --report recover-report.json
```

Gate every delivery in a folder as one batch, apply into the tree and
sync its tree manifest in the same run; then check the merged tree for
drift at any later time (`--check` exit 0 PASS, 1 drift FAIL, 2
manifest missing NOT_RUN):

```sh
python3 tools/integration/integration_gate.py verify-all-lanes \
  /path/to/deliveries --apply-to /path/to/majlis-tree \
  --sync-tree-manifest --report all-lanes-report.json
python3 tools/integration/integration_gate.py sync-tree-manifest \
  /path/to/majlis-tree --check --report tree-check.json
python3 tools/integration/integration_gate.py sync-tree-manifest \
  /path/to/majlis-tree
```

Run this lane's own tests from the delivery root:

```sh
python3 -m unittest discover -s tools/integration/tests -v
```

## Measured results (slice 8 delivery)

103 unittest cases pass (`python3 -m unittest discover -s
tools/integration/tests -v`): the 95 slice-1..7 cases unchanged
plus 8 new slice-8 cases, each injecting the change *during* the
inventory (a patched `os.read` mutating the tree after a chosen
chunk, or a patched `os.readlink` retargeting mid-recording) --

- **Inventory stability while hashing/recording** (slice 8): a
  file over one read chunk appended to mid-hash FAILs naming it
  changed during inventory and writes no manifest, then syncs
  cleanly recording the appended bytes/hash exactly, and the same
  append during `--check` FAILs as changed-during-inventory with
  the manifest byte-identical; a same-size in-place overwrite of
  the already-read head with atime/mtime restored is caught by
  ctime alone; a file replaced mid-hash by another regular file
  (identity) or by a symlink to an outside victim (named, not
  followed, victim untouched, its content nowhere in the later
  clean manifest) FAILs writing nothing, the concurrent version
  preserved; a symlink retargeted between the two recording
  readlinks FAILs naming the target change, then records the
  settled target; a recorded file, a recorded symlink and a
  recorded empty directory all changed while a later file is
  hashing are each named by the post-walk re-verification; new
  entries appearing in the root and a subdirectory already
  visited are named as entries appeared; and ignored
  `__pycache__`/bytecode churn during the walk does not fail the
  inventory. Every FAIL above leaves no manifest (or the existing
  manifest byte-identical in `--check`), and every settled tree
  then syncs and checks PASS.

Slice 7 measured results (still covered by the same suite):

95 unittest cases then: the 89 slice-1..6 cases (five of
them updated only where slice 7 changes the semantics they assert:
manifest version 2 -> 3, the v1 upgrade target, unknown-version
corruption now at version 4, and a symlink alone no longer
blocking sync) plus 6 new slice-7 cases --

- **Symlink entries recorded without following them** (version 3):
  relative, directory, broken, absolute-outside and
  escaping-directory links plus a link inside a link-only
  directory are recorded sorted with verbatim targets; the
  outside file's content and the outside directory's entries are
  nowhere in the manifest, link targets contribute no file
  entries, and the link-only directory is not recorded empty.
  `--check` names a retargeted link (`symlink_target_changed`), a
  removed link, an added link and a file replaced by a symlink
  (named as both `removed` and `symlinks_added`) in the detail
  and JSON `drift`, manifest byte-identical after check; sync
  absorbs it and check then PASSes. A manifest path that is a
  symlink to an outside victim file FAILs in both modes with the
  victim and the link untouched, a custom manifest symlink is
  refused likewise, and a manifest path through a symlinked
  directory inside the tree FAILs writing nothing outside. A
  hand-downgraded version 2 manifest checks FAIL naming the
  symlink it could not record, then sync upgrades it to version
  3. Corrupt slice-7 fields (non-list `symlinks`, missing / empty
  / non-string target, duplicate symlink, escaping symlink path,
  a path recorded as both file and symlink, a symlink recorded as
  containing recorded files, unknown version 4) FAIL in both
  modes left byte-identical. A `CON` symlink and a symlink `Foo`
  beside `foo/x.py` each FAIL sync writing nothing.

Slice 6 measured results (still covered by the same suite, with
the version-number updates noted above):

89 unittest cases then: the 83 slice-1..5 cases plus 6 slice-6
cases --

- **Empty directories + executable bit in the tree manifest**
  (version 2): physically empty directories recorded sorted (a
  nested empty leaf represents its parents; a directory holding
  only ignored `__pycache__` content is not recorded), each file's
  `executable` flag true/false as chmodded; re-sync unchanged is
  not rewritten. `--check` names an added and a removed empty
  directory and an executable-bit flip as their own drift kinds
  (detail + JSON `drift`), content untouched so not also
  `changed`, manifest byte-identical after check; a file appearing
  inside a recorded empty directory is named as both a file
  addition and an empty-directory removal. A hand-written version 1
  manifest checks FAIL naming exactly the executable file and the
  empty directory it could not record, then sync upgrades it to
  version 2; a version 1 manifest with neither upgrades on sync
  with the upgrade named. Corrupt slice-6 fields (non-bool
  `executable`, non-list/duplicate/escaping `empty_directories`, an
  empty directory that contains recorded files, unknown version 3)
  FAIL in both modes left byte-identical. An empty `CON` directory
  and an empty `Foo` beside `foo/x.py` each FAIL sync writing
  nothing.

Slice 5 measured results (still covered by the same suite):

83 unittest cases: the 70 slice-1+2+3+4 cases plus 13 slice-5
cases --

- **Tree-manifest sync**: deterministic inventory excluding itself,
  journal, `__pycache__`/bytecode; re-sync of an unchanged tree
  rewrites nothing (bytes and mtime asserted); `--check` reports
  added/removed/changed drift by name and in the JSON `drift` field
  without touching the manifest, sync absorbs drift and check then
  PASSes; missing manifest is NOT_RUN with CLI exits 2/0/1 measured;
  corrupt existing manifest FAILs in both modes left byte-identical;
  a symlink and a `CON.txt` in the tree each FAILed sync writing
  nothing then (the symlink half is superseded by slice 7
  recording links); a pending recovery journal blocks sync and
  check; a
  custom manifest path outside the tree syncs and checks.
- **Verify-all-lanes**: a directory delivery plus a ZIP delivery are
  discovered in name order (non-deliveries ignored), gated, applied
  and tree-manifest-synced in one run, after which `--check` PASSes
  and a later edit is caught as named drift; an empty/missing root
  FAILs writing nothing; duplicate declared lane ids FAIL before
  apply with both lanes still gated and the tree untouched; one
  tampered lane blocks the whole batch (tree untouched, tree
  manifest NOT_RUN); a root that is itself a delivery gates solo;
  `--sync-tree-manifest` without `--apply-to` FAILs; the CLI form
  exits 0 with tree + manifest written.

Slice 4 measured results (still covered by the same suite):

- **Process kill + recovery, end to end**: a child process applying a
  lane is SIGKILLed by the write hook after the first of three files;
  the partial tree and a journal in state `applying` (applied list =
  first file) are asserted on disk, a new apply is then blocked by
  the pending journal writing nothing, `recover` restores the tree
  byte-for-byte (overwritten file back, created file absent,
  unrelated file untouched, journal gone), and re-applying then
  PASSes with no journal left behind.
- **Recovery never guesses**: corrupt `journal.json` FAILs and is
  kept with the tree unchanged; `preparing` and `committed` journals
  are cleaned with the tree kept as-is; a created file since changed
  concurrently FAILs recovery, is preserved, and the journal is kept;
  `recover` with no journal is NOT_RUN (CLI exit 2).
- **Backup disk-full fail-safe**: free-space preflight (mocked
  `disk_usage` free=1) blocks before any write; ENOSPC injected into
  the backup snapshot aborts before the first target write with
  nothing written and no journal left; ENOSPC injected into the
  second file write mid-apply rolls the first file back.
- **Concurrent modification**: a later destination changed, a new
  file appearing at a destination, and an ancestor directory replaced
  by a file, each injected between writes, each abort the apply with
  the concurrent content preserved and earlier writes rolled back; a
  change injected during backup snapshotting aborts before any
  target write.

The gate also verifies its own delivery (OVERALL PASS, see the
delivery report in Knowledge).

## NOT_TESTED / limits

- Real `cargo` and `flutter` toolchains are NOT installed on this
  machine: their branches are measured with fake runners recording argv
  + cwd, and real-toolchain runs stay NOT_RUN until a lane delivery is
  gated on a machine that has them. Real npm was measured (above).
- No real Majlis tree merge was performed: apply was measured only into
  temporary test trees. Merging stays Leader's I-00 step after reviewer
  acceptance.
- Windows behaviour is guarded by rejecting Windows-unsafe names on
  every host and by pure-function runner-resolution tests, but the tool
  was run on Linux only: real Windows extraction, cmd.exe shim starting
  and MAX_PATH behaviour are NOT_TESTED.
- Journal/rollback/recovery are measured on Linux temp trees,
  including a real SIGKILL of a child process mid-apply. Power loss /
  OS crash durability is NOT_TESTED: file fsync + directory fsync are
  issued (directory fsync is best-effort where the platform refuses
  it), but no power-cut or filesystem-crash run was measured, and
  real Windows filesystem behaviour (directory fsync, replace
  semantics, case-insensitive collisions rejected by rule on every
  host) is NOT_TESTED -- no Windows run was measured.
- Concurrent-modification detection is measured with changes injected
  between writes. The residual check-then-replace window (a change
  landing between the final per-file check and the atomic replace,
  or after the post-apply hash check) cannot be closed portably
  without filesystem CAS/locking and is NOT_TESTED; such a change can
  still be overwritten or survive undetected. A concurrent actor
  deleting/replacing the journal itself is likewise outside the
  measured scope: recovery treats a missing `journal.json` as
  "crash before any write", so journal tampering is NOT_TESTED --
  do not edit or delete `.integration-gate-journal/` by hand; run
  `recover` instead.
- Backup disk-full is measured with injected ENOSPC and a mocked
  free-space reading, not a real full filesystem; a filesystem that
  fills between the free-space check and the snapshot is caught by
  the snapshot failure path (nothing written), and one that fills
  mid-apply by the rollback path, but neither was measured on a real
  full device. The journal+backup live inside the target tree, so
  they consume target-disk space (accounted in the free-space
  preflight) and a target on a read-only/full filesystem cannot be
  applied to at all -- fail-safe, nothing written.
- Tree-manifest sync is measured on Linux temp trees. Since slice 7
  it records symlinks by verbatim target without following them:
  an absolute or tree-escaping target is inventory data only and
  is never opened or recreated by this tool, so a consumer must
  not blindly recreate recorded links; a target with non-UTF-8
  bytes cannot be recorded faithfully and FAILs the sync naming
  the link; Windows symlink/junction creation and semantics are
  NOT_TESTED (no Windows run). Since slice 6 it records empty
  directories and each file's executable bit;
  other permissions, ownership and timestamps are still not
  recorded, so a change to those alone is not drift between
  inventories, and what the
  executable bit means on Windows (where it is not a filesystem
  property) is NOT_TESTED -- a tree synced on Linux and checked on
  Windows may name executable-bit drift that is really a host
  difference. Since slice 8 a file, symlink or directory changing
  *during* the inventory walk FAILs it writing nothing (measured
  with changes injected mid-hash, mid-readlink and after
  recording; see Measured results), but this is detection, not
  snapshot isolation: a change landing after the final
  re-verification (including the existing/custom manifest changing
  between that check and its load or atomic replace), a change
  that preserves the whole signature (coarse filesystem timestamp
  granularity, a writer able to restore ctime, inode reuse with
  identical size/mode/timestamps), and signature semantics on
  Windows (where ctime is creation time and inode identity
  differs) or on network filesystems are NOT_TESTED. Directory
  timestamps alone are deliberately not compared, so a
  timestamp-only touch of a directory, or ignored-content churn,
  during the walk does not fail the inventory. The post-walk
  re-verification is metadata + readlink + listing only, not a
  second hash. Very large trees are hashed in full on every
  sync/check -- no incremental cache is measured or claimed.
- Verify-all-lanes discovery is one level deep by design and was
  measured with directory + ZIP deliveries in a temp folder; a
  deliveries folder on a network filesystem, or deliveries arriving
  while discovery runs, are NOT_TESTED.
- ZIPs larger than the tool's own entry/total limits, and a delivery
  whose only tests live in a second Python test directory (discovery
  runs the shallowest one; declare `test_command` for more), remain
  outside the measured scope.
