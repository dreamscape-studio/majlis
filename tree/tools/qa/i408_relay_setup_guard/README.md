# I-408 — Relay-setup contract guard

Read-only Python-stdlib checker for a relay setup file (JSON config or
code/text snippet). It enforces the contract assigned by Leader (seq 21378):

1. **https only** — at least one relay URL must be present and every URL in
   the file must be `https` with a host. `http`, `ws` and `wss` are
   rejected, as are URLs with userinfo credentials or a secret-looking
   query parameter (`token`, `api_key`, `secret`, `password`, `key`, `auth`).
2. **No secret in code** — literal assignments to `api_key`, `client_secret`,
   `access_key`, `private_key`, `secret`, `password`, `passwd` or `token`,
   literal `Authorization: Bearer ...` values, and PEM private-key blocks
   are rejected. Environment lookups (`os.environ[...]`, `${...}`, `env:`)
   and obvious placeholders (`<from-vault>`, `REDACTED`, ...) are allowed.
   The guard never echoes a matched secret value.
3. **Fail closed without permission** — an explicit permission marker must
   be present and true: `"permission_granted": true` or
   `"permission": {"granted": true}` in JSON, or
   `relay_permission_granted = True` in code. A missing marker is
   `PERMISSION_MISSING`; an explicit false is `PERMISSION_DENIED`.
   Permission is never assumed.

## Usage

```text
python3 relay_setup_guard.py <relay-setup-file> [...]
python3 -m unittest test_relay_setup_guard -v
```

Exit codes: `0` clean, `1` contract violations (JSON list on stdout),
`2` usage / unreadable / empty / invalid-JSON input.

Violation codes: `INSECURE_SCHEME`, `MISSING_RELAY_URL`, `INVALID_URL`,
`URL_CREDENTIALS`, `SECRET_IN_URL_QUERY`, `SECRET_IN_CODE`,
`PERMISSION_MISSING`, `PERMISSION_DENIED`.

`samples/clean.json` passes (exit 0); `samples/planted.json` plants an
`http` URL, a literal secret and no permission marker (exit 1).

## Scope limits

This guard checks setup files only. It does not connect to a relay, does
not prove a real relay enforces TLS or permission at runtime, and does not
scan binary files or formats other than text/JSON.
