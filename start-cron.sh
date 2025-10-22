#!/bin/bash
set -euo pipefail

# ensure log file exists
mkdir -p /var/log
touch /var/log/oekofen_cron.log

# start cron in background and forward log to stdout so `docker logs` shows it
service cron start || cron
tail -F /var/log/oekofen_cron.log

