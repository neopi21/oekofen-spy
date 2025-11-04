#!/bin/sh
set -e

# Wait for InfluxDB health endpoint before starting main loop
INFLUX_URL=${INFLUX_URL:-http://influxdb:8086}
HEALTH_URL="$INFLUX_URL/health"
RETRIES=0
MAX_RETRIES=60
SLEEP=2

echo "Waiting for InfluxDB at $HEALTH_URL"
until [ "$RETRIES" -ge "$MAX_RETRIES" ]
do
  if curl -sS "$HEALTH_URL" | grep -q 'ready for queries and writes'; then
    echo "InfluxDB is ready"
    break
  fi
  echo "InfluxDB not ready yet - retry $RETRIES/$MAX_RETRIES"
  RETRIES=$((RETRIES+1))
  sleep $SLEEP
done

if [ "$RETRIES" -ge "$MAX_RETRIES" ]; then
  echo "InfluxDB did not become ready after $MAX_RETRIES attempts" >&2
fi

echo "Starting collector loop"
while true; do
  python /app/Python3/oekofen2influx.py || echo "collector run failed, will retry"
  sleep 60
done
