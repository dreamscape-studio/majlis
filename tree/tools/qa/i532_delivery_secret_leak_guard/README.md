# I-532 R1 delivery secret-leak guard

Scans delivery reports/manifests for secret-like values (synthetic
patterns only; no real secret is used anywhere in this package).
Findings print file, line and kind only — the suspected value is
never echoed.

## Usage

    python3 delivery_secret_leak_guard.py FILE...

Exit codes: 0 clean, 1 findings, 2 usage/absent/unreadable.

## What flags

- Labelled values: `api_key`, `access_token`, `client_secret`,
  `password`/`passwd`, `secret`, `token`, `credential`/
  `credentials`, Arabic كلمة السر / كلمة المرور / المفتاح /
  رمز الوصول / بيانات الاعتماد, and ENV-style
  ENV-style names ending in _KEY, _TOKEN, _SECRET or _PASSWORD
  — with colon or equals, quoted, backticked, bold or bare,
  including a colon inside the bold markup (a bold label whose
  colon sits before the closing marks), in English and Arabic.
- `Authorization: Bearer ...` and `Authorization: Basic ...`.
- Known synthetic prefixes (`sk-live-`, `ghp_`, `github_pat_`,
  `xoxb-`, `AKIA...`, `AIza...`, `*_live_`, `glpat-`), JWT shape,
  private-key headers, and URLs with an embedded password.
- Secrets inside code fences still flag: a fence is not redaction.

## What passes

- A bare SHA-256 alone (labelled or not), other bare hashes, a
  commit hash, and a UUID alone.
- Safe references to a secret's existence/storage without its
  value, in English or Arabic (for example: the api key is in
  secure storage, value withheld; كلمة السر محفوظة في التخزين
  الآمن دون قيمتها).
- Placeholders: `[REDACTED]`, `<your-password>`, `${SERVICE_TOKEN}`,
  `***`, `none`, `required`, `example...` placeholder values.
- Prose such as a password policy line or a `token_count:` field.

## Verification (exact commands and results)

    python3 -m unittest
    # Ran 33 tests ... OK

    python3 delivery_secret_leak_guard.py samples/clean.md
    # exit 0

    python3 delivery_secret_leak_guard.py samples/planted.md
    # 5 findings (labelled-secret, bearer-token, labelled-secret,
    # labelled-secret, labelled-secret),
    # values withheld; exit 1

    python3 delivery_secret_leak_guard.py /nonexistent/nope.md
    # exit 2

    python3 delivery_secret_leak_guard.py
    # exit 2

    sha256sum -c MANIFEST.sha256
    # 6/6 OK from a clean extraction

## NOT TESTED

- BLOCKED: non-implementer re-review (Muse 20), Leader acceptance,
  gate I-00, merge and CI, since 2026-12-28; owner: Muse 20 then
  Leader; next: independent review with evidence
- NOT DONE YET: production/CI wiring; owner: Leader; next: name a
  wiring slice after gate I-00
