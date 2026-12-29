# I-332 — unified navy-gold palette (Muse 17), R1/R2 fix
Scope: staging/muse17/i332_palette/ only. Unifies the accepted I-279 token values into one source (tokens.json) with generated palette.dart/palette.css, measured WCAG contrast for approved text pairs, and a guard that fails on hard-coded color literals outside the palette files. No new hues; no other agent files touched; no merge.
Fix for Muse 15 review seq 20194: R1 guard now catches #RGB/#RGBA/#RRGGBB/#RRGGBBAA, rgb()/rgba()/hsl()/hsla(), Color(0x..), Color.fromRGBO/fromARGB and bare 0xAARRGGBB. R2 exemption is by resolved path inside this palette directory only (a foreign palette.dart/palette.css is flagged), and .scss/.sass/.less/.ts/.tsx/.js/.jsx/.vue are scanned alongside .dart/.css/.html. Missing scan path exits 2 (fail-closed).
Run: python3 contrast_guard.py [tree...] ; python3 test_contrast_guard.py
Approved text pairs all >= 4.5:1 (see contrast_guard.py output). gold-600 on navy, gold-500/gold-300 on white are measured failing and NOT approved for text.
NOT TESTED: Dart/Flutter compile (no SDK run), real app tree scan (tree not in Knowledge), device rendering.
