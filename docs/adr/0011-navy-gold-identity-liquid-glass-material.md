# ADR-0011: Navy-gold identity, liquid glass as material, tokens as single source

- Status: accepted (governing)
- Decision date: 2026-12-30 (liquid-glass layer ordered that day;
  the navy-gold identity it layers over is older and recorded in
  the project README)
- Record written: 2027-01-01 (eleventh record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — the README identity line
  and the shipped theme, glass, and motion code — not from memory
  alone, and it does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: the visual identity every Majlis surface shares: deep navy
  field, gold for the leader, sky and teal for members, the
  three-heads triangle icon named in the README, liquid glass as a
  material layer over that identity, and motion feel from shared
  tokens. Colour, glass, and motion values live in single-source
  token classes that screens read; screens never hard-code their
  own glass or motion values — the governing rule, with the
  measured exceptions declared in the limits below. Out of scope:
  per-screen layout, copy, the Simple/Pro disclosure shape
  (ADR-0005), which actions need approval (ADR-0010), and any
  app-wide light theme, which returns only by a new owner
  decision.
- Staleness trigger: re-check this record at the first light-theme
  or user-theme proposal, at the first on-device contrast and
  readability session, at the first screen that needs a colour or
  material outside the tokens, or at the first store-listing icon
  and screenshot set — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The README states the identity in one line: Arabic-first,
navy-gold identity — deep navy, gold leader, sky and teal members,
three-heads triangle icon. The shipped theme
(`tree/app/lib/main.dart`) is dark: scaffold deep navy `#0A1628`,
primary gold `#D4AF37`, secondary sky `#4FC3F7`, tertiary teal
`#2EC4B6`, surface navy `#12233F`. Gold is not decoration; it marks
the leader, and sky/teal mark members, so colour carries role
meaning across the team surfaces.

On 2026-12-30 the owner ordered the design styles he had sent to
be applied in Majlis, not only collected. The shipped answer is a
liquid-glass material layer (`tree/app/lib/features/design/`
`liquid_glass.dart`): translucent fill, backdrop blur, specular
top-edge highlight, and soft shadow over a navy field with gold
and teal glows, so the blur has light to refract. The file states
the rule plainly: identity stays navy-gold; glass is a material
layer over it. Tokens are the single source — every screen reads
`MajlisGlass`, never hard-codes glass values — and the locked
identity colours are re-declared there unchanged.

Motion follows the same discipline
(`tree/app/lib/features/design/motion_tokens.dart`): one premium
ease-out curve as the default, one spring overshoot for playful
entrances, three durations, and reduced motion honoured in one
place by collapsing duration to zero. Screens read `MajlisMotion`,
never hard-code curves or durations.

The limits are part of the decision. The app theme is dark navy
and there is no app-wide light theme and no user theme choice,
but the shipped tree is not uniformly dark: the routed Knowledge
list and detail screens wrap themselves in a light brightness
over a light surface, a declared exception until conformed or
separately decided. Token discipline is likewise governing, not
yet complete: hard-coded colours remain outside the design and
theme files, and the Knowledge slice carries fallback tokens
whose navy and gold differ from the locked values, marked in
code to be replaced by the design tokens at integration — that
replacement is owed work, not done. Motion tokens are clean.
Glass accessibility is guarded, not proven: the strong-fill rule
for body text is a stated rule, not enforced — the glass surface
defaults to the thinner fill and most call sites take the
default — while reduced transparency genuinely swaps blur for
the solid navy surface. On-device contrast, TalkBack, and
large-text readability are NOT TESTED. The
three-heads triangle icon is named in the README; a shipped,
store-ready icon asset set is not claimed here. Colour carries
role meaning, so no state may be colour alone — labels and shapes
must say what colour says.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Stock platform theme, identity added later** — rejected: the
   navy-gold identity is how the product is recognised, and
   retrofitting identity over screens built on defaults means
   reworking every surface; identity first, screens built on it.
2. **Light theme first or light/dark pair from day one** —
   rejected for the first complete version: two themes double the
   contrast, glass, and screenshot verification surface before any
   device proof exists for one. A light theme returns only by a
   new owner decision.
3. **Glass replacing the identity — generic frosted look** —
   rejected: the 2026-12-30 order was to apply the sent styles in
   Majlis, and the shipped rule keeps identity navy-gold with
   glass as material over it; a generic glass look would make
   Majlis indistinguishable from any other app.
4. **Per-screen hard-coded colours, blur, and curves** — rejected:
   values drift screen by screen, reduced-motion and
   reduced-transparency cannot be honoured in one place, and no
   audit can prove the identity is consistent. Tokens are the
   single source.
5. **Navy-gold identity locked, liquid glass as material over it,
   motion from shared tokens, accessibility guards and limits
   declared** — chosen.

## Decision

Majlis ships one dark navy-gold identity — deep navy `#0A1628`
field, gold `#D4AF37` leader, sky `#4FC3F7` and teal `#2EC4B6`
members, three-heads triangle icon — with liquid glass as a
material layer over that identity and motion from shared tokens,
colour, glass, and motion values read from single-source token
classes and never hard-coded per screen as the governing rule,
with the recorded limits, that the app theme is dark with no
app-wide light theme or user theme choice while the Knowledge
screens ship a declared light exception, that hard-coded colours
and differing Knowledge fallback tokens remain as owed
conformance work, that the strong-fill body-text rule is stated
but unenforced, that glass contrast and readability on device
are NOT TESTED, that a store-ready icon set is not claimed, and
that no state may be colour alone, stated wherever the identity
claim is described (owner: Nero, 2026-12-30).

## Consequences

Easier:

- Every screen inherits the same identity by reading tokens, so a
  new surface looks like Majlis without a design negotiation.
- Reduced motion and reduced transparency are honoured in one
  place each, instead of per-widget goodwill.
- Role colour is consistent: gold leader and sky/teal members mean
  the same thing on every team surface.

Harder:

- A screen needing a colour, material, or curve outside the tokens
  must extend the token classes deliberately; quick local values
  are forbidden, which is slower in the moment.
- Dark app theme with a light Knowledge exception is two reading
  experiences in one app until conformed or separately decided;
  users and store reviewers who expect a light theme get the
  honest answer that none is offered app-wide.
- Glass over glows makes contrast background-dependent, so every
  new glass surface owes a readability check the token values
  alone cannot prove.

Watched (evidence that would reopen this record):

- First on-device contrast and readability session: body text on
  strong fill, gold on navy, and glass over glows at large text
  sizes, in RTL?
- First light-theme or user-theme proposal: named cost of doubling
  the verification surface, new owner decision.
- First screen needing values outside the tokens: extend tokens or
  redesign the screen — never a local exception. The existing
  hard-coded colours and Knowledge fallback tokens are conformed
  to the locked values, or this record is superseded saying why
  not.
- Knowledge light exception: conformed to the navy identity, or
  kept by a separate owner decision naming reading surfaces.
- Strong-fill rule: enforced by default or by check, or the rule
  is rewritten to match what ships.
- First store-listing icon and screenshot set: three-heads triangle
  icon real, legible small, and consistent with the identity?

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
On-device contrast, TalkBack, human visual review of the glass
layer, and the store icon set are also NOT TESTED.
