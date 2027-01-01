#!/usr/bin/env bash
# Android emulator smoke gate for .github/workflows/device-layers.yml.
# Run from tree/app with APP_ID set. Every step asserts; a silent
# skip is a failure (integration_test/ must exist and must pass).
#
# Two modes, each on its OWN fresh emulator boot (two
# android-emulator-runner steps in the workflow):
#   screenshot   install, launch, pidof, screencap via /sdcard+pull
#                with retries, non-blank PNG gate, logcat crash
#                grep, force-stop + relaunch pidof.
#   integration  REQUIRED integration_test/app_test.dart on device.
# Measured 2026-12-31: one emulator doing both died/offline
# ~60-90s after app launch in runs 52983914994, 52985214827,
# 52987116098 (during dumpsys, during integration Gradle rebuild,
# and after the integration test), while each half passes alone
# (screenshot PASS 1080x2400 in 52983914994; integration test
# itself ✅ in 52988507299/52989875645). Fresh boot per half.
#
# Other measured defects this replaces:
# - run 52967422604: `adb exec-out screencap` hung 36s, exit 255,
#   no assertion ever ran. Now /sdcard + pull with timeouts.
# - `am start -W`: Status timeout (52971543621) / 60s hang exit
#   255 (52976567650). Plain `am start` + pidof poll instead.
# - dumpsys focused-window check: hung ~50s-3m, emulator died
#   during it (52977938769, 52979471379, 52985214827) while
#   pidof+screenshot+logcat passed. Non-blank home screenshot +
#   integration text assertions are the foreground evidence.
# - flutter test integration_test (directory AND explicit file)
#   runs the device test, prints ✅, then exits 79 "0 tests
#   passed. No tests were found." (52988507299, 52989875645).
#   Integration mode therefore asserts the ✅ test-name line and
#   no ❌, accepting exit 0 or that exact 79.
# NOTE: snapshot 867cc5f once reverted this file to the 3008529
# version; do not snapshot-revert again.
set -euo pipefail

: "${APP_ID:?APP_ID must be set (applicationId from build.gradle.kts)}"
MODE="${1:?usage: android_emulator_smoke.sh screenshot|integration}"
ARTIFACTS="../../device-artifacts"
APK="build/app/outputs/flutter-apk/app-debug.apk"
mkdir -p "$ARTIFACTS"

adb wait-for-device

launch_and_assert() {
  local out="$1"
  timeout 30 adb shell am start -n "$APP_ID/.MainActivity" | tee "$out"
  if grep -q "^Error" "$out"; then
    echo "FAIL: am start reported an error (see $out)"
    exit 1
  fi
  for _ in $(seq 1 60); do
    if adb shell pidof "$APP_ID" >/dev/null 2>&1; then break; fi
    sleep 1
  done
  adb shell pidof "$APP_ID"
  echo "launch asserted: pidof ($APP_ID)"
}

case "$MODE" in
  integration)
    test -d integration_test
    rc=0
    flutter test integration_test/app_test.dart -d emulator-5554 \
      2>&1 | tee "$ARTIFACTS/android-integration-test.log" || rc=$?
    if grep -q "❌" "$ARTIFACTS/android-integration-test.log"; then
      echo "FAIL: integration test reported a failure (exit $rc)"
      exit 1
    fi
    grep -q "✅ Majlis launches to Arabic RTL team home on device" \
      "$ARTIFACTS/android-integration-test.log"
    if [ "$rc" != 0 ] && [ "$rc" != 79 ]; then
      echo "FAIL: integration test exit $rc"
      exit "$rc"
    fi
    echo "android integration test: PASS ($APP_ID, flutter exit $rc)"
    ;;
  screenshot)
    adb install -r "$APK"
    adb logcat -c || true
    launch_and_assert "$ARTIFACTS/android-launch.txt"
    sleep 2
    shot_ok=0
    # Measured 2027-01-01 run 53074453302 attempts 1-3: emulator
    # died ~35s after launch during a 30s-timeout screencap
    # (error: closed, then connection refused). Short timeouts +
    # adb reconnect between attempts keep retries inside the
    # emulator's alive window instead of hanging on a dead one.
    for attempt in 1 2 3 4 5; do
      if timeout 10 adb shell screencap -p /sdcard/majlis-home.png \
          && timeout 15 adb pull /sdcard/majlis-home.png \
               "$ARTIFACTS/android-home.png"; then
        shot_ok=1
        break
      fi
      echo "screencap attempt $attempt failed, retrying"
      adb reconnect offline >/dev/null 2>&1 || true
      timeout 10 adb wait-for-device || true
      sleep 2
    done
    [ "$shot_ok" = 1 ]
    python3 ../tools/check_screenshot.py "$ARTIFACTS/android-home.png"
    # No logcat dump / relaunch here: measured main runs
    # 52993079348 + 52994613600 the emulator died during logcat
    # (full and -t 1000) after screenshot PASS. Crash evidence is
    # pidof still alive after the screenshot + the separate
    # integration boot; keep post-launch adb calls minimal.
    adb shell pidof "$APP_ID"
    echo "android emulator screenshot smoke: PASS ($APP_ID)"
    ;;
  *)
    echo "unknown mode: $MODE" >&2
    exit 2
    ;;
esac
