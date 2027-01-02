# ADR-0002: Default language — device locale among the 14 launch locales, English fallback

- Status: accepted (governing)
- Decision date: 2026-12-31
- Record written: 2027-01-01 (second record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records and the shipped code, not
  from memory alone)
- Owner: Nero (DreamScape Studio)
- Scope: `tree/app/lib/l10n/l10n_catalog.dart` (the 14 launch
  locales, `fallbackLanguageCode`, `resolveDeviceLanguageCode`),
  `tree/app/lib/main.dart` (`localeListResolutionCallback`),
  `tree/app/lib/l10n/arb/` (the catalogs the resolution selects
  from), and `README.md` (the locale-wiring statement). Translation
  quality and any future in-app language picker are out of scope.
- Staleness trigger: re-check this record at the first real-device
  language check, the first in-app language setting, or the first
  locale added beyond the launch 14 — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

Majlis is an Arabic-first product with 14 UI languages before launch
(ar en fr es de pt it ru tr fa ur hi zh ja; ar/fa/ur full RTL), and
the catalog wiring landed 2026-12-31. Until the decision, "Arabic
first" was ambiguous in code: the catalog lists Arabic first, so
Flutter's default resolution would serve Arabic to every device
whose language is unsupported, while supported non-Arabic devices
would get their own language only by framework default. The default
had to be decided explicitly, in one place, before launch, without
weakening the Arabic-first identity or forcing Arabic on users whose
device already states another supported preference. The decision is
reversible: it is one resolution function and one callback.

## Alternatives considered

The alternatives below are the default-language shapes assessed
against those constraints; the record does not claim each was
formally debated.

1. **Arabic always by default** — rejected: it turns Arabic-first
   identity into a barrier for the other 13 launch audiences, who
   would have to find a language setting in a language they may not
   read before the app becomes usable.
2. **English always by default** — rejected: it contradicts the
   Arabic-first product decision and makes the home audience the
   one that has to change a setting first.
3. **Device locale, Arabic fallback** (the framework default given
   the catalog order) — rejected: an unsupported-language device
   silently lands in Arabic with full RTL, which reads as a bug to
   that user, and the behaviour would rest on list order rather
   than a stated rule.
4. **First-launch language picker before any UI** — rejected: for
   the first version it adds a blocking step and a settings
   surface to build, translate, and test in 14 locales before the
   device itself has been asked; the device preference already
   answers the question for supported languages.
5. **Device locale when it is one of the 14, English otherwise** —
   chosen.

## Decision

Majlis opens in the first supported language in the device's ordered
preference list when one of the 14 launch locales is present
(ar/fa/ur with full RTL) and in English otherwise, resolved
explicitly through `resolveDeviceLanguageCode` rather than by
catalog order (owner: Nero, 2026-12-31). An explicit locale
override seam already exists in `main.dart` for settings/tests;
when a user-facing setting ships it must compose with this default,
as watched below.

## Consequences

Easier:

- A supported device needs no setting and no first-launch step; the
  app speaks the language the device already chose.
- Arabic-first stays true where it matters: Arabic is first in the
  catalog, fully RTL, and an Arabic device opens in Arabic.
- The rule lives in one pure function with one caller, so reversing
  or refining it later is a small, testable change.

Harder:

- Every launch locale must actually be complete before launch; a
  device that resolves to a half-translated catalog now reaches it
  by default, not by choice.
- English fallback is a product statement to unsupported-language
  users, not a neutral default; adding locales is the only fix.
- Region variants collapse to language code (for example ar-EG
  serves the ar catalog); dialect-specific catalogs would need a
  new record, not a quiet edit.
- Screenshots, support answers, and bug reports now arrive in any
  of 14 languages by default; reproducing a UI issue means matching
  the reporter's resolved locale.

Watched (evidence that would reopen this record):

- First real-device language check: does an Arabic device open in
  Arabic RTL and an unsupported device in English, on hardware?
- First in-app language setting: a user override must compose with
  this default, not fight it.
- First locale beyond the launch 14: the fallback population
  shrinks and the English-fallback statement should be re-read.
- Human translation review per locale: a locale that fails review
  should not be a silent default.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
Device behaviour of the resolution itself is also NOT TESTED.
