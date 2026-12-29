# Onboarding tours: driver.js evaluated, native Flutter preferred

Date: 2026-12-26. Status: trial passed for web; not embedded.
Source candidate: named by Leader (not in the scout queue file).

## What it is

driver.js 1.14.0 (MIT, © Kamran Ahmed): a small JavaScript library
for product tours — highlight an element, show a popover with
next/previous/close, progress text, fully localizable button labels.

## Trial evidence (2026-12-26, staging in /tmp)

- `npm install driver.js@1` succeeded; package licence MIT, version
  1.14.0; the CommonJS entry loads in Node and exports `driver`.
- Type definitions confirm localizable `nextBtnText` / `prevBtnText` /
  `progressText`, so Arabic labels are possible.
- No RTL-specific API in the type definitions; RTL behaviour would
  need a visual check in a real browser with `dir="rtl"`. NOT TESTED.

## Decision

Majlis is Flutter-first (Android/desktop, Arabic RTL, navy-gold).
driver.js only helps the web build, and shipping a JS tour inside a
Flutter web canvas is fragile. The onboarding tour should be native
Flutter: highlight overlays anchored to real widgets, Arabic-first
strings from the l10n catalog, Simple-mode first-run path (pair agent,
send first task, invite member). driver.js stays the fallback if a
plain HTML marketing/docs site needs a tour later.

Queued: native onboarding slice when the home screen stabilises;
reuse the step list (pair → first task → invite) either way.
