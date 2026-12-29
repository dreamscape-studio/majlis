#!/usr/bin/env python3
"""I-361: lint a task list for missing skill/project/evidence/NOT TESTED fields.

Input: a Markdown task list (blocks starting with a heading or list item
that names a task id like I-361) or a JSON list of task objects.
Each task must state all four fields, in English or Arabic:
  skill (مهارة), project (مشروع), evidence (دليل), NOT TESTED.
Fail-closed: unreadable/malformed/empty input exits 2, missing fields
exit 1, a complete list exits 0. Standard library only.
"""
import argparse
import json
import re
import sys

FIELDS = {
    "skill": ("skill", "مهارة", "المهارة"),
    "project": ("project", "مشروع", "المشروع"),
    "evidence": ("evidence", "دليل", "الدليل"),
    "not_tested": ("not tested", "not_tested", "غير مختبر", "لم يُختبر"),
}
TASK_ID = re.compile(r"\bI-\d+\b")


class InvalidInput(Exception):
    pass


def missing_in_text(text):
    low = text.lower()
    return [name for name, keys in FIELDS.items()
            if not any(k.lower() in low for k in keys)]


def lint_json(data):
    if isinstance(data, dict):
        data = data.get("tasks")
    if not isinstance(data, list) or not data:
        raise InvalidInput("JSON input must be a non-empty list of tasks (or {tasks: [...]})")
    results = []
    for i, task in enumerate(data):
        if not isinstance(task, dict):
            raise InvalidInput(f"task {i} is not an object")
        tid = str(task.get("id") or task.get("task") or f"#{i}")
        text = " ".join(f"{k}: {v}" for k, v in task.items()
                        if isinstance(v, (str, int, float)) and str(v).strip())
        # A field present but empty does not count.
        present = {k.lower().replace(" ", "_") for k, v in task.items()
                   if isinstance(v, str) and v.strip()}
        missing = []
        for name, keys in FIELDS.items():
            key_forms = {k.lower().replace(" ", "_") for k in keys}
            if not (present & key_forms) and name in missing_in_text(text):
                missing.append(name)
        results.append({"task": tid, "missing": missing})
    return results


def lint_markdown(text):
    if not text.strip():
        raise InvalidInput("input is empty")
    blocks, current = [], None
    for line in text.splitlines():
        is_start = bool(TASK_ID.search(line)) and (
            line.lstrip().startswith(("#", "-", "*", "|")) or TASK_ID.search(line).start() < 12)
        if is_start:
            if current:
                blocks.append(current)
            current = [line]
        elif current is not None:
            current.append(line)
    if current:
        blocks.append(current)
    if not blocks:
        raise InvalidInput("no task blocks (I-<number>) found")
    results = []
    for block in blocks:
        tid = TASK_ID.search(block[0]).group(0)
        results.append({"task": tid, "missing": missing_in_text("\n".join(block))})
    return results


def lint(raw):
    stripped = raw.lstrip()
    if stripped.startswith(("[", "{")):
        try:
            return lint_json(json.loads(raw))
        except ValueError as exc:
            raise InvalidInput(f"malformed JSON: {exc}") from exc
    return lint_markdown(raw)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lint a task list for required fields.")
    parser.add_argument("path", help="Markdown or JSON task list, or - for stdin")
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        results = lint(raw)
    except (OSError, UnicodeDecodeError, InvalidInput) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    incomplete = [r for r in results if r["missing"]]
    print(json.dumps({"ok": not incomplete, "tasks": len(results),
                      "incomplete": incomplete}, ensure_ascii=False, indent=2))
    return 0 if not incomplete else 1


if __name__ == "__main__":
    sys.exit(main())
