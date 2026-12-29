# Majlis skill audit — 2026-12-28 (evidence in ~/workspace/majlis only)

Method: tracked tree (349 files, HEAD 9ad92c4 before this fix), git log, named-skill grep (only 6 skills named in tree, all in i265 README; handoff hits are feature-research false positives), functional artifact+test mapping. Mention/index/assignment != served. Parent gate gates/skills-serve-projects/PROJECTS.md assigns more skills SERVING Majlis (e.g. android_static_gates, brainstorming, red_team) than tree evidence supports — flagged, not edited (parent syncs).

## Served Majlis with evidence: 27/74

- arabic_writing_rtl: 14 ARB files tree/app/lib/l10n/arb/; i183_bidi_control_guard tests; title مجلس main.dart
- architecture_decision_records: 12 decision docs tree/docs/ (E2EE/relay/key-storage/voice...)
- brand_guidelines: navy #0A1628/gold #D4AF37 identity main.dart+README; web shell fixed this audit
- code_review_protocol: executor!=reviewer README; non-executor reviews named MERGE-QUEUE.md
- design_theme_system: qa token slices i163 palette/i165+i195 typography/i167+i184 spacing/i170 radius, merged+tests (not yet wired into app theme)
- domain_modeling: tree/core/majlis_core.py + tree/core-rust mirror, core tests 5/5
- formal_ledger_judge: integration_gate.py hash manifest + MERGE-QUEUE ledger; commits 12065a8/8994307 hash-verified merges
- frontend_design_craft: main.dart navy-gold theme, home/knowledge screens, flutter test 98/98 this audit
- git_guardrails: local-only/no-push commits; artifact .gitignore fixes e562a7e, 62604ee
- handoff: MERGE-QUEUE owner/reviewer/next-action handoffs (named grep hits in FEATURE-CENSUS are feature research, not skill)
- implementation_planning: named in i265 README; numbered I-lanes MERGE-QUEUE
- mcp_connector_builder: tree/connectors TS registry/policy/audit+tests (connector layer; MCP protocol itself NOT TESTED)
- parallel_agent_dispatch: 29 qa slices tree/tools/qa/iNNN_* merged, WIP cap 12 README
- productivity_second_brain: knowledge feature: screens/search/cache/pagination + widget tests
- release_hardening: integration gate PASS/FAIL/NOT_RUN + tree-manifest sync, 103/103 tests; no public release (publishing gated)
- research_synthesis: tree/docs/SCOUT-INTEGRATION-2026-12-26.md, COMPARATORS-ALMA-ORCA.md
- skill_vetting: tree/docs/THIRD-PARTY-LICENCES.md trialled-not-embedded register
- studio_delivery_gate: tree/docs/I00-GATE-2026-12-25.md + integration gate
- subagent_driven_development: I-lane slices single-owner exclusive paths, MERGE-QUEUE
- systematic_debugging: named in i265 README (single named application)
- teaching_new_agents: tree/docs/ONBOARDING.md + lane assignments
- test_driven_development: named in i265 README; 54 tracked test files
- threat_modeling: named in i265 README; e2ee docs, i178 private-knowledge guard
- uiux_audit: i153 accessibility-semantics + i202 focus-order guards merged+tests (qa only, not app-wide wired)
- verification_before_completion: named in i265 README; evidence+NOT TESTED discipline MERGE-QUEUE
- verified_delivery_discipline: named in i265 README; sha256-verified merge commits
- web_accessibility_audit: THIS AUDIT: web shell was Flutter scaffold (14 guard violations); fixed lang/dir/title/viewport/theme/noscript + guard 8/8. Before: only i153/knowledge Semantics

## Integrated / adjacent / not-tested for Majlis: 32/74

- active_learning: no Majlis artifact named
- agent_eval_harness: qa guards are harness-like; no eval harness artifact in tree
- agent_forensics_human_gate: connectors audit.ts exists; skill not named/applied as gate
- android_device_verify: no android/ folder, no device run
- android_static_gates: no android/ folder in tree/app (linux+web only)
- architecture_diagramming: no diagram artifact in tracked tree
- brainstorming: thinking set adopted 2026-12-25; no named Majlis application in tree
- business_finance_planning: price/payout open Nero decision; no plan artifact
- codebase_architecture_improvement: layer layout exists; skill never named/applied
- council: no named Majlis application in tree
- data_analytics: censuses are counts; no analytics artifact
- devils_advocate: no named Majlis application in tree
- first_principles: no named Majlis application in tree
- free_deals_radar: free-relay census is adjacent; skill not applied
- git_worktree_isolation: exclusive paths used instead; no worktree evidence
- grill_me: no named Majlis application in tree
- inversion: no named Majlis application in tree
- issue_triage: merge queue is triage-like; skill not named/applied
- local_model_agent_setup: LOCAL-MODEL-GLIMMER.md doc/trial only, weights not embedded, no laptop/hardware
- pre_mortem: no named Majlis application in tree
- recent_research_30d: scout integration overlaps research_synthesis; not separately evidenced
- red_team: sender-forgery/replay declared open; no red-team artifact (signing = Nero decision)
- repo_token_economy: no Majlis artifact
- second_order_effects: no named Majlis application in tree
- skill_creator: created skills; did not serve Majlis surface
- studio_capability_gate: feature/agent census exists; gate skill not evidenced in tree
- the_jury: no named Majlis application in tree
- throwaway_prototype: staging/lane-a iroh trial only, not accepted/merged
- web_reach_readonly: scout discipline; not Majlis surface
- webapp_testing: flutter test 98/98 is unit/widget; no webapp/browser test artifact
- writing_editing: docs exist; skill not evidenced
- writing_for_agents: lane READMEs exist; skill not evidenced

## Blocked / not Majlis: 15/74

- arabic_seo_geo: publishing stopped/gated
- art_media_studio: no Majlis media surface; publishing gated
- book_pdf_verification: books lane, not Majlis
- book_reel_pipeline: daily novels + reels stopped
- career_profile: not Majlis
- content_strategy_marketing: publishing stopped/gated
- game_feel: games direct-ask only
- godot_merge_review: games direct-ask only
- html_game_android_apk: games direct-ask only
- infographic_design: no Majlis infographic surface
- lecture_question_solving: college lane, not Majlis
- licensed_3d_asset_editing: 3D/games direct-ask only
- motion_studio: reels/publishing stopped
- quadruped_robotics: no hardware/project
- video_tools_ffmpeg: video/publishing stopped

## Gap fixed this audit (web_accessibility_audit + brand_guidelines)
tree/app/web/index.html+manifest.json were untouched Flutter scaffold: no lang/dir, title/description/apple-title majlis_app/'A new Flutter project.', viewport commented out, theme/background #0175C2 (not navy), no noscript. Guard found 14 violations pre-fix (15 with noscript rule). Fixed to lang=ar dir=rtl, مجلس title/description, active zoomable viewport, theme-color/background #0A1628, manifest lang/dir, noscript Arabic fallback. Gold #D4AF37 on navy #0A1628 contrast computed 8.62:1 (AA).
Exclusive paths: tree/app/web/index.html, tree/app/web/manifest.json, tree/tools/qa/web_accessibility_audit/**. No publishing, no sender-signing code, no licence decision, STANDING-ORDERS untouched, Pachat not notified.

## Tests run this audit
- web_a11y_guard on real web: OK exit 0; on scaffold fixture: 15 violations exit 1; unittest 8/8 OK
- integration gate tests: 103/103 OK; l10n checker tests 35/35 OK; core tests 5/5 OK
- flutter test --no-pub (toolchains/flutter): 98/98 passed
- flutter build web --no-pub: Built build/web; built index.html carries lang=ar dir=rtl + title مجلس, manifest theme_color #0A1628 (verified in build output)

## NOT TESTED
BLOCKED: real-device/Android/iOS/macOS (no platform folders/hardware route), sender signing (Nero decision), app licence (Nero decision), publishing (Nour approval), local-model deployment (no laptop/hardware), relay/E2EE wiring into UI (decision/merge queue).
NOT DONE YET: manual keyboard + screen-reader journey on built web app (skill rule: automated is floor; owner=Leader/next web build review), wiring qa design/a11y token guards into app theme (owner=I-lane), default-language scope confirmation for pinned lang=ar (owner=Nero decision; guard values change if English default), non-executor review of this fix (owner=reviewer lane).
