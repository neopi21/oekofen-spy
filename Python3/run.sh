#!/bin/bash
set -euo pipefail

# If INTERVAL_SECONDS is set, run the script in a loop with that interval (in seconds).
APP=/app/oekofen2influx.py

if [ ! -f "$APP" ]; then
  echo "Missing $APP"
  exit 1
fi

if [ -n "${INTERVAL_SECONDS:-}" ]; then
  echo "Starting loop, interval ${INTERVAL_SECONDS}s"
  while true; do
    python3 $APP || true
    sleep ${INTERVAL_SECONDS}
  done
else
  python3 $APP
fi
