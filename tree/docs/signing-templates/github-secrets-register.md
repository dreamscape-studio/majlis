# O8 — CI secret names register (names only, never values)

Values live in the Secure Vault / CI secret store only.
This file is the complete list of names the release workflow may read.
Any new signing secret gets a row here first, with owner and purpose.

| Name | Purpose | Owner | Rotation |
|---|---|---|---|
| `ANDROID_KEYSTORE_BASE64` | Upload keystore, base64, decoded in CI temp dir only | Nero | On leak or personnel change |
| `ANDROID_KEYSTORE_PASSWORD` | Keystore password | Nero | With keystore |
| `ANDROID_KEY_ALIAS` | Key alias (not secret, kept here for one source) | Nero | With keystore |
| `ANDROID_KEY_PASSWORD` | Key password | Nero | With keystore |
| `IOS_CERTIFICATE_P12_BASE64` | Distribution certificate + key, base64 | Nero | Yearly, on expiry |
| `IOS_CERTIFICATE_PASSWORD` | P12 password | Nero | With certificate |
| `IOS_PROVISIONING_PROFILE_BASE64` | App Store provisioning profile | Nero | On expiry / capability change |
| `APPLE_ID` | Notarization account | Nero | On change |
| `APPLE_APP_SPECIFIC_PASSWORD` | Notarization credential | Nero | On leak |
| `WINDOWS_CERTIFICATE_PFX_BASE64` | Authenticode certificate, if bought | Nero | On expiry |
| `WINDOWS_CERTIFICATE_PASSWORD` | PFX password | Nero | With certificate |

Rules:
- CI decodes key material into a temp directory outside the checkout,
  deletes it in an `always()` cleanup step, and never uploads it as an artifact.
- Logs must never print secret values or decoded paths' contents.
- Fork pull requests never receive signing secrets; release builds run
  only from protected refs with required reviewer approval.
- The public certificate SHA-256 fingerprint is NOT a secret:
  publish it in release notes and docs for user verification.
