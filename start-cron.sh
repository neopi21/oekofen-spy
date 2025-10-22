#!/bin/bash
set -euo pipefail

# ensure log file exists
mkdir -p /var/log
touch /var/log/oekofen_cron.log

# start cron in foreground so the container keeps running
cron -f >> /var/log/oekofen_cron.log 2>&1

