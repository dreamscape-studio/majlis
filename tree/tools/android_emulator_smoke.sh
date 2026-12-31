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

# Launch + assert alive AND focused, polling in real time.
# `am start -W` Status is recorded but is not the verdict: measured
# run 52971543621 cold launch reported "Status: timeout"
# (WaitTime 11457) while the app was still starting on the
# swiftshader emulator, and the old grep killed the job before any
# real assertion ran. A hard launch Error still fails immediately;
# ok/timeout both proceed to pidof + focused-window polls, and the
# screenshot/logcat/integration gates below remain mandatory — a
# hung or crashed app fails those, not silently passes.
launch_and_assert() {
  local out="$1"
  adb shell am start -W -n "$APP_ID/.MainActivity" | tee "$out"
  if grep -q "^Error" "$out"; then
    echo "FAIL: am start reported an error (see $out)"
    exit 1
  fi
  grep -E "Status: (ok|timeout)" "$out"
  for _ in $(seq 1 60); do
    if adb shell pidof "$APP_ID" >/dev/null 2>&1; then break; fi
    sleep 1
  done
  adb shell pidof "$APP_ID"
  local focused=0
  for _ in $(seq 1 60); do
    adb shell dumpsys window windows > "$ARTIFACTS/android-window.txt" || true
    if grep -E "mCurrentFocus|mFocusedApp" "$ARTIFACTS/android-window.txt" \
        | grep -q "$APP_ID"; then
      focused=1
      break
    fi
    sleep 1
  done
  if [ "$focused" != 1 ]; then
    echo "FAIL: $APP_ID never became the focused window"
    grep -E "mCurrentFocus|mFocusedApp" "$ARTIFACTS/android-window.txt" || true
    exit 1
  fi
  echo "launch asserted: pidof + focused window ($APP_ID)"
}

launch_and_assert "$ARTIFACTS/android-launch.txt"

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

# Integration test reinstalls the app; relaunch and re-assert
# alive + focused (same launch_and_assert gate as first launch).
launch_and_assert "$ARTIFACTS/android-relaunch.txt"
echo "android emulator smoke: PASS ($APP_ID)"
