#!/usr/bin/env python3
"""Voice-permission matrix guard (I-255 + I-263, Muse 20, G1/20).

Fail-closed static check of a declared voice-permission matrix for مجلس.
It never requests a real permission; it only judges the declaration.

Matrix shape:
  {"permissions": [
     {"permission": "microphone",
      "purpose": "why the user is asked, in plain words",
      "scope": "once" | "session" | "while_in_use",
      "prior_decision": "none" | "granted" | "denied"
                        | "denied_explicit" | "permanently_denied",
      "action": "request" | "use" | "none",
      "purpose_ref": "feature:<slug>" | "screen:<slug>"
                     | "flow:<slug>" | "task:I-<n>"}]}

Rules (all fail closed; unknown values are violations, never passes):
  R-PURPOSE    action=request without a non-blank declared purpose.
  R-PERMANENT  scope permanent/always/forever, whatever the action:
               a voice grant must stay revocable and time-bounded.
  R-REREQUEST  action=request after denied_explicit/permanently_denied:
               an explicit refusal is final for prompting; the user may
               still change it themselves in system settings.
  R-SCHEMA     malformed matrix/row, unknown enum value, empty
               'permissions' list, or unknown extra field (top/row).
  R-USE        action=use without prior_decision=granted.
  R-PURPOSE-SYMBOLIC  action=request whose purpose is a placeholder or
               generic phrase (also padded with extra words: a listed
               placeholder token or generic phrase anywhere in the
               text), symbols/digits only, under three letter words or
               under nine letters, one repeated word, or only the
               permission name (English, Arabic or abbreviated
               synonyms) plus generic access words (judged after NFKC,
               format and diacritic removal, casefold, punctuation
               folding).
  R-PURPOSE-DUP  the same normalised purpose text declared for two
               request rows: each prompt needs its own specific purpose.
  R-PURPOSE-REF  action=request without a checkable reference: a
               purpose_ref field (feature:/screen:/flow:<slug> or
               task:I-<n>, no slug segment a placeholder), or the same form
               embedded in the purpose text. Format only; the registry
               the reference points into is not consulted here.
  Cross-row:   R-REREQUEST also fires when a final denial and a request
               for the same permission (name normalised: NFKC, format
               chars removed, whitespace folded, casefold) sit in
               different rows. Purpose blankness is judged after
               removing zero-width/format characters.

Exit codes: 0 clean, 1 violations found, 2 unreadable/invalid input file.
Stdlib only.
"""
import json
import re
import sys
import unicodedata
from dataclasses import dataclass

ALLOWED_SCOPES = {"once", "session", "while_in_use"}
PERMANENT_SCOPES = {"permanent", "always", "forever"}
PRIOR_DECISIONS = {"none", "granted", "denied",
                   "denied_explicit", "permanently_denied"}
FINAL_DENIALS = {"denied_explicit", "permanently_denied"}
ACTIONS = {"request", "use", "none"}
ROW_FIELDS = {"permission", "purpose", "scope", "prior_decision", "action",
              "purpose_ref"}
REF_RE = re.compile(r"^(?:(?:feature|screen|flow):[a-z0-9][a-z0-9-]{2,}"
                    r"|task:I-\d+)$")
REF_IN_TEXT_RE = re.compile(
    r"\b(?:feature|screen|flow):[a-z0-9][a-z0-9-]{2,}\b|\btask:I-\d+\b")
PLACEHOLDER_SLUGS = {"tbd", "todo", "xxx", "xx", "x", "test", "example",
                     "placeholder", "none", "null", "na", "dummy",
                     "fixme", "lorem", "ipsum"}
GENERIC_TOKENS = {"access", "permission", "permissions", "use", "using",
                  "usage", "only", "now", "إذن", "الإذن", "للإذن",
                  "الوصول", "للوصول", "وصول", "استخدام", "الاستخدام",
                  "استعمال", "الاستعمال", "تشغيل", "فقط", "الآن"}
# Arabic / abbreviated synonyms for permission names (B2): a purpose that
# only restates the permission, in either language, is still symbolic.
PERMISSION_SYNONYMS = {
    "microphone": {"mic", "microphone", "microphones", "الميكروفون",
                   "ميكروفون", "المايكروفون", "مايكروفون", "المايك",
                   "مايك"},
    "speaker": {"speaker", "speakers", "السماعة", "سماعة", "مكبر",
                "الصوت", "صوت"},
    "camera": {"camera", "cam", "الكاميرا", "كاميرا"},
    "location": {"location", "gps", "الموقع", "موقع"},
    "notifications": {"notification", "notifications", "الإشعارات",
                      "إشعارات", "الاشعارات", "اشعارات"},
    "contacts": {"contact", "contacts", "جهات", "الاتصال"},
    "storage": {"storage", "التخزين", "تخزين"},
    "bluetooth": {"bluetooth", "البلوتوث", "بلوتوث"},
}
# Placeholder tokens / generic phrases rejected anywhere in the purpose,
# not only as the whole text (B1). Phrases match as token sequences.
PLACEHOLDER_TOKENS = {"tbd", "todo", "placeholder", "xxx", "fixme",
                      "lorem", "ipsum", "لوريم", "إيبسوم"}
GENERIC_PHRASES = (
    ("improve", "experience"), ("improve", "user", "experience"),
    ("improving", "experience"), ("enhance", "experience"),
    ("general", "use"), ("general", "purpose"),
    ("general", "purposes"), ("as", "needed"), ("when", "needed"),
    ("لتحسين", "التجربة"), ("تحسين", "التجربة"),
    ("لأغراض", "عامة"), ("أغراض", "عامة"), ("استخدام", "عام"),
    ("حسب", "الحاجة"), ("عند", "الحاجة"))


def _norm_name(name):
    s = unicodedata.normalize("NFKC", name)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Cf")
    return re.sub(r"\s+", " ", s).strip().casefold()


def _visible_text(value):
    s = "".join(ch for ch in value if unicodedata.category(ch) != "Cf")
    return s.strip()


def _norm_purpose(text):
    s = unicodedata.normalize("NFKC", text)
    s = "".join(ch for ch in s
                if unicodedata.category(ch) not in ("Cf", "Mn")
                and ch != "\u0640")
    s = "".join(" " if unicodedata.category(ch)[0] in "PS" else ch
                for ch in s)
    return re.sub(r"\s+", " ", s).strip().casefold()


_PLACEHOLDER_RAW = (
    "tbd", "todo", "n/a", "na", "none", "null", "purpose", "permission",
    "test", "example", "placeholder", "x", "xx", "xxx", "general use",
    "for general purposes", "improve experience",
    "to improve experience", "as needed", "الغرض", "غرض",
    "لأغراض عامة", "أغراض عامة", "استخدام عام", "لتحسين التجربة",
    "تحسين التجربة", "حسب الحاجة", "عند الحاجة", "للميزة", "الميزة",
    "لوريم إيبسوم")
PLACEHOLDER_PURPOSES = {_norm_purpose(t) for t in _PLACEHOLDER_RAW}


def _judged_purpose(purpose):
    """Purpose text with any embedded reference token removed."""
    return REF_IN_TEXT_RE.sub(" ", purpose)


def _symbolic_reason(purpose, permission):
    norm = _norm_purpose(_judged_purpose(purpose))
    if norm in PLACEHOLDER_PURPOSES:
        return "purpose is a placeholder or generic phrase"
    tokens = [t for t in norm.split() if any(ch.isalpha() for ch in t)]
    if not tokens:
        return "purpose has no letters (symbols or digits only)"
    if PLACEHOLDER_TOKENS & set(tokens):
        return "purpose contains a placeholder token"
    for phrase in GENERIC_PHRASES:
        n = len(phrase)
        if any(tuple(tokens[i:i + n]) == phrase
               for i in range(len(tokens) - n + 1)):
            return "purpose contains a generic phrase"
    if len(tokens) < 3:
        return "purpose is under three words, too symbolic to judge"
    if sum(ch.isalpha() for t in tokens for ch in t) < 9:
        return "purpose has too little letter content to judge"
    if len(set(tokens)) == 1:
        return "purpose is one repeated word"
    allowed = GENERIC_TOKENS | set(_norm_purpose(permission).split())
    for key in _norm_purpose(permission).split():
        allowed |= PERMISSION_SYNONYMS.get(key, set())
    if set(tokens) <= allowed:
        return "purpose only restates the permission name"
    return None


def _valid_ref(value):
    if not isinstance(value, str) or not REF_RE.match(value):
        return False
    slug = value.split(":", 1)[1]
    if any(seg in PLACEHOLDER_SLUGS for seg in slug.split("-")):
        return False
    return len(set(slug.replace("-", ""))) > 1


def _has_checkable_ref(row, purpose):
    if "purpose_ref" in row:
        return _valid_ref(row["purpose_ref"])
    if isinstance(purpose, str):
        return any(_valid_ref(m.group(0))
                   for m in REF_IN_TEXT_RE.finditer(purpose))
    return False


def _check_purpose_dup(rows):
    seen, out = {}, []
    for row in rows:
        if not isinstance(row, dict) or row.get("action") != "request":
            continue
        purpose = row.get("purpose")
        if not isinstance(purpose, str):
            continue
        norm = _norm_purpose(_judged_purpose(purpose))
        if not norm:
            continue
        name = row.get("permission")
        if norm in seen:
            out.append(Violation(
                "R-PURPOSE-DUP", name if isinstance(name, str) else "-",
                f"purpose duplicates the one declared for {seen[norm]!r}"))
        else:
            seen[norm] = name
    return out


@dataclass(frozen=True)
class Violation:
    code: str
    permission: str
    detail: str

    def __str__(self):
        return f"{self.code} [{self.permission}] {self.detail}"


def check_matrix(matrix):
    """Return a list of Violation; empty means the matrix is clean."""
    if not isinstance(matrix, dict) or not isinstance(
            matrix.get("permissions"), list):
        return [Violation("R-SCHEMA", "-",
                          "top level must be an object with a "
                          "'permissions' list")]
    violations = []
    for key in matrix:
        if key != "permissions":
            violations.append(Violation("R-SCHEMA", "-",
                                        f"unknown top-level field {key!r}"))
    if not matrix["permissions"]:
        violations.append(Violation("R-SCHEMA", "-",
                                    "'permissions' list is empty"))
    for i, row in enumerate(matrix["permissions"]):
        violations.extend(_check_row(i, row))
    violations.extend(_check_cross_row(matrix["permissions"], violations))
    violations.extend(_check_purpose_dup(matrix["permissions"]))
    return violations


def _check_cross_row(rows, existing):
    """Final denial in one row + request in another, same permission."""
    denied, requested = {}, {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = row.get("permission")
        if not isinstance(name, str) or not _norm_name(name):
            continue
        key = _norm_name(name)
        if row.get("prior_decision") in FINAL_DENIALS:
            denied[key] = name
        if row.get("action") == "request":
            requested[key] = name
    already = {_norm_name(v.permission) for v in existing
               if v.code == "R-REREQUEST"}
    return [Violation("R-REREQUEST", requested[key],
                      "request in another row after final denial "
                      f"for {key!r}")
            for key in sorted(denied.keys() & requested.keys())
            if key not in already]


def _check_row(i, row):
    if not isinstance(row, dict):
        return [Violation("R-SCHEMA", f"row{i}", "row is not an object")]
    name = row.get("permission")
    if not isinstance(name, str) or not _norm_name(name):
        return [Violation("R-SCHEMA", f"row{i}",
                          "missing or blank 'permission'")]
    out = []
    for key in row:
        if key not in ROW_FIELDS:
            out.append(Violation("R-SCHEMA", name,
                                 f"unknown field {key!r}"))
    scope = row.get("scope")
    if scope in PERMANENT_SCOPES:
        out.append(Violation("R-PERMANENT", name,
                             f"scope {scope!r} is a permanent grant"))
    elif scope not in ALLOWED_SCOPES:
        out.append(Violation("R-SCHEMA", name, f"unknown scope {scope!r}"))
    prior = row.get("prior_decision")
    if prior not in PRIOR_DECISIONS:
        out.append(Violation("R-SCHEMA", name,
                             f"unknown prior_decision {prior!r}"))
    action = row.get("action")
    if action not in ACTIONS:
        out.append(Violation("R-SCHEMA", name, f"unknown action {action!r}"))
    if action == "request":
        purpose = row.get("purpose")
        if not isinstance(purpose, str) or not _visible_text(purpose):
            out.append(Violation("R-PURPOSE", name,
                                 "request without a declared purpose"))
        else:
            reason = _symbolic_reason(purpose, name)
            if reason:
                out.append(Violation("R-PURPOSE-SYMBOLIC", name, reason))
        if not _has_checkable_ref(row, purpose):
            out.append(Violation("R-PURPOSE-REF", name,
                                 "request purpose has no checkable "
                                 "reference (purpose_ref feature:/screen:/"
                                 "flow:<slug> or task:I-<n>)"))
        if prior in FINAL_DENIALS:
            out.append(Violation("R-REREQUEST", name,
                                 f"re-request after {prior}"))
    if action != "request" and "purpose_ref" in row \
            and not _valid_ref(row["purpose_ref"]):
        out.append(Violation("R-PURPOSE-REF", name,
                             "malformed purpose_ref"))
    if action == "use" and prior != "granted":
        out.append(Violation("R-USE", name,
                             f"use without grant (prior_decision={prior!r})"))
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: voice_permission_guard.py <matrix.json>",
              file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            matrix = json.load(fh)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"R-SCHEMA [-] cannot read matrix: {exc}", file=sys.stderr)
        return 2
    violations = check_matrix(matrix)
    for v in violations:
        print(v)
    if violations:
        print(f"FAIL: {len(violations)} violation(s)")
        return 1
    print("OK: voice-permission matrix is clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
