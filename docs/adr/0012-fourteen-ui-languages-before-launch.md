# ADR-0012: All 14 UI languages before launch, none added after as a promise

- Status: accepted (governing)
- Decision date: 2026-12-23 (launch scope set at project start;
  the catalogs were completed and wired into the app on
  2026-12-31, which is implementation evidence, not a new
  decision)
- Record written: 2027-01-01 (twelfth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context
  below is reconstructed from project records — the README scope
  line, the shipped locale registry and ARB catalogs, and the
  l10n checkers — not from memory alone, and it does not claim a
  formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: the launch language set and its completeness bar. The
  14 launch locales are ar, en, fr, es, de, pt, it, ru, tr, fa,
  ur, hi, zh, ja (id and ko are not in the launch set), Arabic
  first, ar/fa/ur full RTL. Every UI string key exists in all 14
  catalogs before launch; a new key lands in all 14 in the same
  change, never English-first with translations owed. Out of
  scope: which language a given device starts in (ADR-0002),
  translation quality judgement, user-generated and agent
  content language, and any fifteenth locale, which returns only
  by a new owner decision.
- Staleness trigger: re-check this record at the first proposal
  to launch with fewer than 14, at the first fifteenth-locale
  proposal, at the first human translation review, at the first
  on-device language and RTL session, or at the first string
  surface that cannot go through the catalogs — whichever comes
  first.
- Supersedes: none. Superseded by: none.

## Context

Majlis is an Arabic-first product for a global team surface: the
owner's own language leads, and the people a team invites may
work in any of the other 13. The README states the scope with
its denominator: all 14 UI languages before launch, as
implemented in `tree/app/lib/l10n/arb/`, id/ko explicitly not in
the launch set. That placement matters: language completeness
is part of the one complete version (ADR-0004), not a
post-launch roadmap item, so no launch user is a second-class
citizen waiting for their language.

The shipped registry (`tree/app/lib/l10n/l10n_catalog.dart`)
lists the 14 launch locales Arabic first, marks ar/fa/ur RTL,
and marks every locale complete; its header records that the
catalogs were completed in slices and no scaffold locales
remain. Measured on 2027-01-01, each of the 14 ARB catalogs
carries 195 keys, the coverage checker passes with 14 complete
and 0 scaffolds, and the unused-key checker passes with every
key referenced and none referenced-but-missing. Locale wiring
landed 2026-12-31: gen-l10n catalogs in MaterialApp, device
language resolution through the registry (ADR-0002).

The limits are part of the decision. Key parity is not
translation quality: human translation review is NOT TESTED,
and no native-speaker pass over the 13 non-Arabic catalogs is
claimed. Catalog presence and wiring do not by themselves prove
every screen body string is localized; the README already
declares full screen-body catalog consumption NOT DONE YET, and
hard-coded strings can still exist outside the catalogs.
On-device rendering — RTL layout, plural forms, text expansion
in German or Russian, CJK line breaking — is NOT TESTED; the
emulator and widget evidence behind the wiring is not a device.
The documents also disagree on counts: the README measured 188
keys each on 2026-12-31 and the l10n README carries its own
historical slice counts, while the catalogs measure 195 keys
each on 2027-01-01; the catalogs and checkers are the source,
the documents are stale until refreshed. Finally, completeness
is a continuing cost: every new UI string is 14 translations in
the same change, forever, or this record is being broken
quietly.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Arabic and English at launch, more languages after** —
   rejected: it splits the one complete version (ADR-0004) into
   first-class and waiting users, and retrofitting catalogs
   after screens hard-code strings is the expensive order; the
   catalogs were built before the screens multiplied.
2. **English first, Arabic as one translation among many** —
   rejected: the product is Arabic-first, the owner's language
   leads the registry, and RTL is a launch property of three
   locales, not an afterthought layout mode.
3. **Machine-translate on the fly, no shipped catalogs** —
   rejected: UI strings need reviewed, stable wording for
   approvals and failures (ADR-0010), offline use cannot call a
   translation service, and per-string machine output cannot be
   checked by the coverage gate.
4. **Every language anyone might ask for** — rejected: an
   unbounded set makes completeness unprovable; the launch set
   is a named 14 with id/ko explicitly out, and a fifteenth
   returns only by a new owner decision with its full catalog
   cost named.
5. **A fixed 14 launch locales, complete key parity before
   launch, new keys in all 14 in the same change, limits
   declared** — chosen.

## Decision

Majlis launches with all 14 UI languages complete — ar, en, fr,
es, de, pt, it, ru, tr, fa, ur, hi, zh, ja, Arabic first,
ar/fa/ur full RTL, id/ko not in the launch set — every UI
string key present in all 14 catalogs before launch and every
new key landing in all 14 in the same change, with the recorded
limits, that key parity is not translation quality and human
translation review is NOT TESTED, that catalog wiring does not
prove every screen body string is localized and full
screen-body catalog consumption is NOT DONE YET, that
on-device RTL, plural, expansion, and CJK rendering are NOT
TESTED, and that document key counts are stale against the
measured catalogs, stated wherever the language claim is
described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- No launch user waits for their language; the complete version
  is complete in 14 languages at once.
- Key parity is mechanically checkable: the coverage and
  unused-key gates fail a change that adds a key to fewer than
  14 catalogs, so completeness cannot drift silently.
- RTL is exercised by three launch locales from the start, so
  layout bugs surface in the first version, not a later one.

Harder:

- Every new UI string costs 14 translations in the same change;
  string work is never a one-file edit, and reviewers must judge
  wording they may not read.
- Parity can hide quality: a complete catalog of poor
  translations passes every gate, and only human review — not
  yet done — can catch it.
- Text expansion, plurals, and CJK breaking multiply the layout
  verification surface across every screen, none of it
  device-proven yet.

Watched (evidence that would reopen this record):

- First human translation review: do the 13 non-Arabic catalogs
  read as professional product language, especially approval,
  failure, and safety strings?
- First on-device language session: ar/fa/ur RTL, German and
  Russian expansion, zh/ja line breaking, plural forms at
  counts 0, 1, 2, and many?
- Screen-body catalog consumption: hard-coded strings outside
  the catalogs driven to zero or each exception declared, and
  the stale document counts refreshed from the measured
  catalogs.
- First fifteenth-locale or launch-with-fewer proposal: full
  catalog and verification cost named, new owner decision.
- New-key discipline: any change landing a key in fewer than 14
  catalogs is this record being broken, caught by gate or by
  review.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against
it. Human translation quality, on-device language rendering,
and full screen-body localization are also NOT TESTED.
