# Routing slice

go_router 18.2.1 (BSD-3-Clause, Flutter Authors; trial passed
2026-12-26, adopted 2026-12-27). One declarative route table in
`majlis_router.dart`; screens navigate only through `MajlisRoutes`
constants.

Routes: `/` team home (Simple surface), `/knowledge` list,
`/knowledge/:itemId` deep-link detail resolved against the
repository, `/settings` Simple/Pro toggle, `/pro` Pro-only surface
guarded by redirect to `/settings` in Simple mode. Unknown paths and
unknown item ids land on an Arabic not-found page with a way home —
never a raw error code. Every screen is wrapped RTL here until the
I-03 locale wiring lands; paths stay ASCII.

Tests: `app/test/features/routing/majlis_router_test.dart` (7 tests,
part of the 98/98 app suite as of 2026-12-27:
home RTL, list navigation, detail deep link, unknown id, unknown
path + back home, Pro guard, settings toggle).

NOT TESTED: real-device deep links (no android/ios folders yet),
web URL strategy, state restoration.
