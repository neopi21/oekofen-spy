#!/bin/bash
set -euo pipefail

POLL_INTERVAL=${POLL_INTERVAL:-240}

cd /app
while true; do
  /usr/local/bin/python /app/oekofen2influx.py || true
  sleep "$POLL_INTERVAL"
done
