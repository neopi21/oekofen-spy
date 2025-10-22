#!/bin/bash
set -euo pipefail

# start cron in foreground and tail log
cron && tail -F /var/log/oekofen_cron.log
