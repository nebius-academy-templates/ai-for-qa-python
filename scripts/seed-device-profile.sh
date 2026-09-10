#!/usr/bin/env bash
# Pins a sandbox condition on the device for CI fleets: survives app reinstall
# and process restart. Usage: seed-device-profile.sh <condition> <1|0>
set -euo pipefail
condition="${1:?condition}"
value="${2:?1 or 0}"
serial="${ANDROID_SERIAL:-emulator-5554}"
if [ "$value" = "0" ]; then
  adb -s "$serial" shell settings delete global "sandbox.$condition" >/dev/null || true
else
  adb -s "$serial" shell settings put global "sandbox.$condition" 1
fi
adb -s "$serial" shell settings list global | grep '^sandbox\.' || echo "(no sandbox profile on $serial)"
