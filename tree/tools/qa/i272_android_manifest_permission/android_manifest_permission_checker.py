#!/usr/bin/env python3
"""I-272: least-privilege AndroidManifest permission gate (Muse 8, G1/8).

Static gate (skill: android_static_gates). Fails closed: any permission in
AndroidManifest.xml that is not declared, with a stated purpose, in the
purposes file is a violation. Dangerous permissions need a purpose like
every other permission; high-risk (special-access / signature-adjacent)
permissions and permissions unknown to this gate additionally need an
explicit ``high_risk_ack: true`` in their purpose entry, so a new or
powerful permission can never slip in by merely naming a purpose.

Usage:
    python3 android_manifest_permission_checker.py AndroidManifest.xml purposes.json [--json]

purposes.json shape (either form per permission):
    {"permissions": {
        "android.permission.INTERNET": "relay transport for chat sync",
        "android.permission.SYSTEM_ALERT_WINDOW": {
            "purpose": "incoming-call banner overlay",
            "high_risk_ack": true}}}

Exit codes: 0 = gate passes, 1 = violations found, 2 = usage/parse error
(unreadable or malformed input also fails closed, never passes).
"""

import json
import sys
import xml.etree.ElementTree as ET

ANDROID_NS = "http://schemas.android.com/apk/res/android"
MIN_PURPOSE_CHARS = 8

# Runtime ("dangerous") permission groups, Android platform names.
DANGEROUS = frozenset({
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_BACKGROUND_LOCATION",
    "android.permission.ACTIVITY_RECOGNITION",
    "android.permission.BODY_SENSORS",
    "android.permission.BLUETOOTH_ADVERTISE",
    "android.permission.BLUETOOTH_CONNECT",
    "android.permission.BLUETOOTH_SCAN",
    "android.permission.CALL_PHONE",
    "android.permission.CAMERA",
    "android.permission.GET_ACCOUNTS",
    "android.permission.NEARBY_WIFI_DEVICES",
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.READ_CALENDAR",
    "android.permission.READ_CALL_LOG",
    "android.permission.READ_CONTACTS",
    "android.permission.READ_EXTERNAL_STORAGE",
    "android.permission.READ_MEDIA_AUDIO",
    "android.permission.READ_MEDIA_IMAGES",
    "android.permission.READ_MEDIA_VIDEO",
    "android.permission.READ_PHONE_NUMBERS",
    "android.permission.READ_PHONE_STATE",
    "android.permission.READ_SMS",
    "android.permission.RECEIVE_SMS",
    "android.permission.RECORD_AUDIO",
    "android.permission.SEND_SMS",
    "android.permission.USE_SIP",
    "android.permission.WRITE_CALENDAR",
    "android.permission.WRITE_CALL_LOG",
    "android.permission.WRITE_CONTACTS",
    "android.permission.WRITE_EXTERNAL_STORAGE",
})

# Special-access / high-risk permissions: purpose alone is not enough.
HIGH_RISK = frozenset({
    "android.permission.BIND_ACCESSIBILITY_SERVICE",
    "android.permission.BIND_DEVICE_ADMIN",
    "android.permission.BIND_NOTIFICATION_LISTENER_SERVICE",
    "android.permission.BIND_VPN_SERVICE",
    "android.permission.MANAGE_EXTERNAL_STORAGE",
    "android.permission.QUERY_ALL_PACKAGES",
    "android.permission.REQUEST_INSTALL_PACKAGES",
    "android.permission.SCHEDULE_EXACT_ALARM",
    "android.permission.SYSTEM_ALERT_WINDOW",
    "android.permission.USE_FULL_SCREEN_INTENT",
    "android.permission.WRITE_SETTINGS",
})

# Known normal (install-time) permissions this gate recognises.
NORMAL = frozenset({
    "android.permission.ACCESS_NETWORK_STATE",
    "android.permission.ACCESS_WIFI_STATE",
    "android.permission.CHANGE_NETWORK_STATE",
    "android.permission.CHANGE_WIFI_STATE",
    "android.permission.EXPAND_STATUS_BAR",
    "android.permission.FLASHLIGHT",
    "android.permission.FOREGROUND_SERVICE",
    "android.permission.INTERNET",
    "android.permission.MODIFY_AUDIO_SETTINGS",
    "android.permission.NFC",
    "android.permission.RECEIVE_BOOT_COMPLETED",
    "android.permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS",
    "android.permission.SET_WALLPAPER",
    "android.permission.TRANSMIT_IR",
    "android.permission.USE_BIOMETRIC",
    "android.permission.USE_FINGERPRINT",
    "android.permission.VIBRATE",
    "android.permission.WAKE_LOCK",
})


def classify(name):
    if name in HIGH_RISK:
        return "high_risk"
    if name in DANGEROUS:
        return "dangerous"
    if name in NORMAL:
        return "normal"
    return "unknown"


def parse_manifest(text):
    """Return (entries, violations). entries: list of dicts."""
    violations = []
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return [], ["manifest is not well-formed XML: %s" % exc]
    if root.tag != "manifest":
        return [], ["root element is %r, expected 'manifest'" % root.tag]
    entries = []
    seen = {}
    for elem in root:
        if elem.tag not in ("uses-permission", "uses-permission-sdk-23"):
            continue
        name = elem.get("{%s}name" % ANDROID_NS)
        if name is None:
            violations.append(
                "%s without android:name (plain or missing name fails closed)"
                % elem.tag)
            continue
        name = name.strip()
        if not name:
            violations.append("%s with empty android:name" % elem.tag)
            continue
        if name in seen:
            violations.append("duplicate permission declaration: %s" % name)
            continue
        seen[name] = elem.tag
        entries.append({
            "name": name,
            "element": elem.tag,
            "max_sdk": elem.get("{%s}maxSdkVersion" % ANDROID_NS),
            "class": classify(name),
        })
    return entries, violations


def parse_purposes(text):
    """Return (purposes dict name -> {purpose, high_risk_ack}, violations)."""
    try:
        data = json.loads(text)
    except (ValueError, TypeError) as exc:
        return {}, ["purposes file is not valid JSON: %s" % exc]
    if not isinstance(data, dict) or not isinstance(data.get("permissions"), dict):
        return {}, ["purposes file must be an object with a 'permissions' object"]
    purposes = {}
    violations = []
    for name, entry in data["permissions"].items():
        if isinstance(entry, str):
            purposes[name] = {"purpose": entry, "high_risk_ack": False}
        elif isinstance(entry, dict) and isinstance(entry.get("purpose"), str):
            purposes[name] = {
                "purpose": entry["purpose"],
                "high_risk_ack": entry.get("high_risk_ack") is True,
            }
        else:
            violations.append(
                "purpose entry for %s must be a string or an object with a "
                "'purpose' string" % name)
    return purposes, violations


def check(manifest_text, purposes_text):
    """Return (ok, violations, entries)."""
    entries, violations = parse_manifest(manifest_text)
    purposes, purpose_violations = parse_purposes(purposes_text)
    violations = violations + purpose_violations
    declared = {e["name"] for e in entries}
    for entry in entries:
        name = entry["name"]
        declared_purpose = purposes.get(name)
        if declared_purpose is None:
            violations.append(
                "%s permission %s has no declared purpose (least-privilege "
                "allowlist)" % (entry["class"], name))
            continue
        if len(declared_purpose["purpose"].strip()) < MIN_PURPOSE_CHARS:
            violations.append(
                "declared purpose for %s is empty or too short to review" % name)
        if entry["class"] in ("high_risk", "unknown") and not declared_purpose["high_risk_ack"]:
            violations.append(
                "%s permission %s needs explicit high_risk_ack: true in its "
                "purpose entry" % (entry["class"], name))
    for name in sorted(set(purposes) - declared):
        violations.append(
            "stale purpose declared for %s, which the manifest does not "
            "request" % name)
    return (not violations), violations, entries


def main(argv):
    args = [a for a in argv[1:] if a != "--json"]
    as_json = "--json" in argv[1:]
    if len(args) != 2:
        print("usage: android_manifest_permission_checker.py "
              "AndroidManifest.xml purposes.json [--json]", file=sys.stderr)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            manifest_text = fh.read()
        with open(args[1], encoding="utf-8") as fh:
            purposes_text = fh.read()
    except OSError as exc:
        print("FAIL closed: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    ok, violations, entries = check(manifest_text, purposes_text)
    if as_json:
        print(json.dumps({
            "ok": ok,
            "permissions": entries,
            "violations": violations,
        }, ensure_ascii=False, indent=2))
    elif ok:
        print("OK: %d permission(s), all declared with purposes" % len(entries))
        for entry in entries:
            print("  %s [%s]" % (entry["name"], entry["class"]))
    else:
        print("FAIL: %d violation(s)" % len(violations))
        for violation in violations:
            print("  - %s" % violation)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
