#!/usr/bin/env python3
"""Simple CSV importer: lit les fichiers CSV dans /data/csv et poste la dernière ligne dans InfluxDB v2.
Conçu pour être exécuté périodiquement (cron/loop)."""
import os
import glob
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# Config via env
DATA_DIR = os.environ.get("CSV_DIR", "/data/csv")
INFLUX_URL = os.environ.get("INFLUX_URL", "http://influxdb:8086")
INFLUX_TOKEN = os.environ.get("INFLUX_TOKEN", "changeme-token")
INFLUX_ORG = os.environ.get("INFLUX_ORG", "my-org")
INFLUX_BUCKET = os.environ.get("INFLUX_BUCKET", "oekofen")

client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = client.write_api(write_options=SYNCHRONOUS)

def process_file(path):
    try:
        with open(path, encoding='latin-1') as f:
            lines = [l.strip() for l in f.readlines() if l.strip()]
        if not lines:
            return
        last = lines[-1]
        parts = last.split(";")
        # time in parts[0] and parts[1] often date/time; we'll not use it as timestamp
        for i, val in enumerate(parts[2:], start=2):
            # try convert to float
            try:
                v = float(val.replace(',', '.'))
            except Exception:
                v = val
            p = Point("oekofen").tag("source_file", os.path.basename(path)).field(f"col_{i}", v)
            write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=p)
        print(f"Imported last line from {os.path.basename(path)}")
    except Exception as e:
        print("Error processing", path, e)

def run():
    files = sorted(glob.glob(os.path.join(DATA_DIR, "*.csv")))
    if not files:
        print("No CSV files in", DATA_DIR)
        return
    for f in files:
        process_file(f)

if __name__ == '__main__':
    run()
