#!/usr/bin/env python3
"""O3 lane-a11y static gate: TalkBack / Switch Access source checks.

Read-only scan of Majlis app lib/. Each rule names a defect class that
the semantics-tree probe measured on 2026-12-30 (see REPORT.md).
Exit 1 while any FAIL rule hits; WARN rules never fail the gate.
`--selftest` plants one bug per rule in a temp tree and proves every
rule can fail (a gate that cannot fail is not a gate).
"""
import re
import sys
import tempfile
from pathlib import Path

SCREEN_FILES = [
    "main.dart",
    "features/home/team_home_screen.dart",
    "features/chat/chat_screen.dart",
    "features/knowledge/knowledge_list_screen.dart",
    "features/knowledge/knowledge_detail_screen.dart",
    "features/routing/majlis_router.dart",
    "features/design/liquid_glass.dart",
]


def read(lib: Path, rel: str) -> str:
    p = lib / rel
    return p.read_text(encoding="utf-8") if p.exists() else ""


def sites(src: str, pattern: str):
    for m in re.finditer(pattern, src):
        yield src.count("\n", 0, m.start()) + 1, m


def check(lib: Path):
    fails, warns = [], []
    srcs = {rel: read(lib, rel) for rel in SCREEN_FILES}
    all_src = "\n".join(srcs.values())

    # R1 locale: no locale/delegates -> TalkBack voice + Material
    # strings (Collapsed, dates) stay English on Arabic screens.
    main = srcs["main.dart"]
    if "MaterialApp" in main and "localizationsDelegates" not in main:
        fails.append("R1 main.dart: MaterialApp has no localizationsDelegates/locale "
                     "(TalkBack TTS language + Material strings not Arabic)")

    # R2 progress indicators without a spoken label.
    for rel, src in srcs.items():
        for line, m in sites(src, r"(Circular|Linear)ProgressIndicator\("):
            window = src[m.start():m.start() + 260]
            if "semanticsLabel" not in window and "semanticsValue" not in window:
                fails.append(f"R2 {rel}:{line}: {m.group(0)} without semanticsLabel")

    # R3 InkWell tap targets must carry button semantics nearby
    # (measured: home nav + GoldAction are FOCUSABLE+tap, not BUTTON).
    for rel, src in srcs.items():
        for line, m in sites(src, r"\bInkWell\("):
            before = src[max(0, m.start() - 400):m.start()]
            if "button: true" not in before and "Semantics(" not in before:
                fails.append(f"R3 {rel}:{line}: InkWell without Semantics(button: true) wrapper")

    # R4 IconButton without tooltip = unlabeled TalkBack stop.
    for rel, src in srcs.items():
        for line, m in sites(src, r"\bIconButton\("):
            window = src[m.start():m.start() + 400]
            if "tooltip:" not in window:
                fails.append(f"R4 {rel}:{line}: IconButton without tooltip")

    # R5 hint-only text fields (label lost as a stable name).
    for rel, src in srcs.items():
        for line, m in sites(src, r"InputDecoration\("):
            window = src[m.start():m.start() + 500]
            if "hintText:" in window and "labelText:" not in window:
                warns.append(f"R5 {rel}:{line}: InputDecoration hintText without labelText")

    # R6 async outcome surfaces must announce, PER SITE (a liveRegion
    # elsewhere in the file must not cover an unannounced banner, and
    # renaming _error -> _sendFailed must not silence the trigger):
    # every MaterialBanner and every conditional error/failure surface
    # needs liveRegion/announce within its own window.
    for rel in SCREEN_FILES:
        src = srcs[rel]
        for line, m in sites(src, r"\bMaterialBanner\("):
            window = src[m.start():m.start() + 700]
            if "liveRegion" not in window and "SemanticsService.announce" not in window:
                fails.append(f"R6 {rel}:{line}: MaterialBanner without liveRegion/announce")
        # A _failureNotice(...) call announces only if the helper's
        # own definition carries liveRegion; a bare helper name must
        # not become a way to silence the rule.
        helper_announces = False
        for _, hm in sites(src, r"Widget _failureNotice\("):
            if "liveRegion: true" in src[hm.start():hm.start() + 700]:
                helper_announces = True
        for line, m in sites(
                src, r"if \(_(error|sendFailed|retryFailed|abandonFailed)\b"):
            # Tight window: a liveRegion belonging to a later surface
            # (e.g. the dead-letter banner count) must not satisfy
            # this site.
            window = src[m.start():m.start() + 400]
            if "liveRegion: true" not in window and "SemanticsService.announce" not in window \
                    and "MaterialBanner(" not in window \
                    and not (helper_announces and "_failureNotice(" in window):
                fails.append(f"R6 {rel}:{line}: error/failure surface without liveRegion/announce")

    # R7 platform accessibility settings honoured somewhere.
    if "accessibleNavigation" not in all_src and "disableAnimations" not in all_src:
        fails.append("R7 lib: MediaQuery accessibleNavigation/disableAnimations never read "
                     "(reducedTransparency flag is never wired)")

    # R8 light surface token without ink text colour in same file
    # (measured contrast 1.17:1 on knowledge detail body text).
    for rel, src in srcs.items():
        if "KnowledgeTokens.surface" in src and "KnowledgeTokens.ink" not in src:
            fails.append(f"R8 {rel}: KnowledgeTokens.surface background, "
                         "KnowledgeTokens.ink never applied to text")

    # R9 pull-to-refresh needs a non-gesture alternative in same file.
    for rel, src in srcs.items():
        if "RefreshIndicator" in src and "Icons.refresh" not in src:
            fails.append(f"R9 {rel}: RefreshIndicator with no refresh button "
                         "(Switch Access cannot pull)")

    # R10 SelectableText = long-press-only copy + sub-48dp textfield node.
    for rel, src in srcs.items():
        for line, _ in sites(src, r"\bSelectableText\("):
            warns.append(f"R10 {rel}:{line}: SelectableText (long-press copy only; "
                         "ensure a copy button + >=48dp or plain Text)")

    # R11 skeleton/placeholder rows must be excluded from semantics.
    for rel, src in srcs.items():
        if ("skeleton" in src.lower() or "placeholder" in src.lower()) \
                and "ExcludeSemantics" not in src:
            warns.append(f"R11 {rel}: liveRegion loading state without ExcludeSemantics "
                         "on placeholder rows (empty TalkBack stops)")

    # R12 clipboard writes need spoken confirmation.
    for rel, src in srcs.items():
        if "Clipboard.setData" in src and "SemanticsService.announce" not in src and "SnackBar" not in src:
            fails.append(f"R12 {rel}: Clipboard.setData with no announce/SnackBar confirmation")

    return fails, warns


PLANTED = {
    "main.dart": "MaterialApp.router(title: 'x');",
    "features/home/team_home_screen.dart": "InkWell(onTap: f, child: Text('x'))",
    "features/chat/chat_screen.dart":
        "IconButton(icon: Icon(Icons.send), onPressed: f); var _error; "
        "if (_retryFailed) Text('x'); if (_abandonFailed) Text('y'); "
        "InputDecoration(hintText: 'x'); Clipboard.setData(d);",
    "features/knowledge/knowledge_list_screen.dart":
        "RefreshIndicator(onRefresh: f, child: c); "
        "Semantics(liveRegion: true, label: 'loading', child: c); skeleton rows; "
        "backgroundColor: KnowledgeTokens.surface;",
    "features/knowledge/knowledge_detail_screen.dart":
        "CircularProgressIndicator(); SelectableText('id'); MaterialBanner(content: t);",
    "features/routing/majlis_router.dart": "LinearProgressIndicator();",
    "features/design/liquid_glass.dart": "",
}


def selftest() -> int:
    with tempfile.TemporaryDirectory() as td:
        lib = Path(td)
        for rel, body in PLANTED.items():
            p = lib / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")
        fails, warns = check(lib)
        got = {f.split()[0] for f in fails} | {w.split()[0] for w in warns}
        want = {f"R{i}" for i in range(1, 13)}
        missing = want - got
        print(f"selftest planted rules fired: {sorted(got)}")
        if missing:
            print(f"SELFTEST FAIL: rules never fired: {sorted(missing)}")
            return 1
        # R6 helper scenarios: _failureNotice counts as announcing
        # only with liveRegion: true in its definition.
        chat = lib / "features/chat/chat_screen.dart"
        for body, want_r6 in [
            ("Widget _failureNotice(String t) => "
             "Semantics(liveRegion: true, child: Text(t)); "
             "if (_retryFailed) _failureNotice('x');", False),
            ("Widget _failureNotice(String t) => "
             "Semantics(liveRegion: false, child: Text(t)); "
             "if (_retryFailed) _failureNotice('x');", True),
            ("Widget _failureNotice(String t) => Text(t); "
             "if (_abandonFailed) _failureNotice('x');", True),
        ]:
            chat.write_text(body, encoding="utf-8")
            r6 = [f for f in check(lib)[0]
                  if f.startswith("R6 features/chat/chat_screen.dart")]
            if bool(r6) != want_r6:
                print(f"SELFTEST FAIL: R6 helper scenario {body!r} "
                      f"want_r6={want_r6} got {r6}")
                return 1
        print("SELFTEST PASS: all 12 rules fail on planted bugs")
        return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    lib = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        Path.home() / "workspace/majlis/tree/app/lib"
    fails, warns = check(lib)
    for w in warns:
        print(f"WARN {w}")
    for f in fails:
        print(f"FAIL {f}")
    print(f"a11y_static_gate: {len(fails)} FAIL, {len(warns)} WARN over {lib}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
