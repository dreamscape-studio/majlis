#!/usr/bin/env bash
# Android emulator smoke gate for .github/workflows/device-layers.yml.
# Run from tree/app with APP_ID set. Every step asserts; a silent
# skip is a failure (integration_test/ must exist and must pass).
#
# Measured defects this replaces (run 52967422604, 2026-12-31):
# `adb exec-out screencap` hung 36s then "error: closed" (exit 255),
# so logcat/pidof/integration_test never ran and the uploaded
# screenshot was never asserted. Screenshot now goes through
# /sdcard + adb pull with retries and a non-blank PNG gate, logcat
# is captured and crash-grepped, and the process/focus are asserted
# before and after the integration test.
set -euo pipefail

: "${APP_ID:?APP_ID must be set (applicationId from build.gradle.kts)}"
ARTIFACTS="../../device-artifacts"
APK="build/app/outputs/flutter-apk/app-debug.apk"
mkdir -p "$ARTIFACTS"

adb wait-for-device
adb install -r "$APK"
adb logcat -c || true

# -W waits for launch and reports Status; a crash-on-start shows here.
adb shell am start -W -n "$APP_ID/.MainActivity" \
  | tee "$ARTIFACTS/android-launch.txt"
grep -q "Status: ok" "$ARTIFACTS/android-launch.txt"

# Process must be alive and the app must be the focused window.
for _ in $(seq 1 30); do
  if adb shell pidof "$APP_ID" >/dev/null 2>&1; then break; fi
  sleep 1
done
adb shell pidof "$APP_ID"
adb shell dumpsys window windows > "$ARTIFACTS/android-window.txt" || true
grep -E "mFocusedApp|mCurrentFocus" "$ARTIFACTS/android-window.txt" \
  | grep -q "$APP_ID"

sleep 5
# screencap via device file + pull (exec-out streaming died in CI).
shot_ok=0
for attempt in 1 2 3; do
  if adb shell screencap -p /sdcard/majlis-home.png \
      && adb pull /sdcard/majlis-home.png "$ARTIFACTS/android-home.png"; then
    shot_ok=1
    break
  fi
  echo "screencap attempt $attempt failed, retrying"
  sleep 3
done
[ "$shot_ok" = 1 ]
python3 ../tools/check_screenshot.py "$ARTIFACTS/android-home.png"

adb logcat -d > "$ARTIFACTS/android-logcat.txt"
if grep -E "FATAL EXCEPTION|Process: $APP_ID.*has died|ANR in $APP_ID" \
    "$ARTIFACTS/android-logcat.txt"; then
  echo "FAIL: crash/ANR for $APP_ID in logcat"
  exit 1
fi
echo "logcat: no FATAL EXCEPTION / death / ANR for $APP_ID"

# Required, never conditional: absent integration_test is a failure.
test -d integration_test
flutter test integration_test -d emulator-5554 \
  2>&1 | tee "$ARTIFACTS/android-integration-test.log"

# Integration test reinstalls the app; relaunch and re-assert alive.
adb shell am start -W -n "$APP_ID/.MainActivity" \
  | tee "$ARTIFACTS/android-relaunch.txt"
grep -q "Status: ok" "$ARTIFACTS/android-relaunch.txt"
sleep 3
adb shell pidof "$APP_ID"
echo "android emulator smoke: PASS ($APP_ID)"
