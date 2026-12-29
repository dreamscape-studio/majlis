# I-473 — Secret scan guard

`secret_scan_guard.py` scans a file or directory tree (read-only, Python
stdlib only) for hardcoded secret-shaped strings: private-key headers, AWS /
GitHub / Slack / Google / OpenAI-style keys, JWTs, bearer tokens, credentials
embedded in URLs, and generic `api_key` / `secret` / `password` / `token`
assignments with a literal value.

- Findings print only `path:line: CODE`. The matched value is never printed,
  so the report cannot itself leak a secret.
- Generic assignments whose value is an obvious placeholder (`YOUR_...`,
  `placeholder`, `changeme`, `${...}`, `<...>`) or an environment reference
  (`os.environ`, `process.env`, `getenv`) are not findings. Provider-shaped
  patterns fire regardless of surrounding words.
- Skipped: `.git`, `__pycache__`, `node_modules`, virtualenvs, `build`,
  binary files, files over 1 MB, and symlinks (never followed).
- Exit codes: `0` clean, `1` findings, `2` usage error or unreadable root
  (fail closed).

Usage:

```text
python3 secret_scan_guard.py <file-or-directory>
python3 -m unittest test_secret_scan_guard -v
```

`clean_sample.txt` must exit 0 and `planted_sample.txt` must exit 1. Every
value in the planted sample and the tests is synthetic and fake. Do not scan
this guard's own directory in CI without excluding the planted sample and the
tests, which intentionally contain secret-shaped strings.

NOT TESTED: entropy-based detection of unknown formats, secrets split across
lines or encoded (base64/hex/reversed), git history, and integration into the
Majlis tree or CI.
