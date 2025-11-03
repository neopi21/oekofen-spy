# -*- coding: utf-8 -*-
# erstellt: Peter Fürle Python3.9
# legt Datenbank und User local auf Raspberry Pi für Ökofen-Spy an.
# zuvor muss mit "pip install influxdb" influx installiert werden.
# nur einmal starten!

"""Initialisation helper for InfluxDB v2.
Creates an organization and a bucket if they don't exist. Requires INFLUX_TOKEN with appropriate rights.
"""
import os
from influxdb_client import InfluxDBClient

INFLUX_URL = os.environ.get("INFLUX_URL", "http://localhost:8086")
INFLUX_TOKEN = os.environ.get("INFLUX_TOKEN")
INFLUX_ORG = os.environ.get("INFLUX_ORG", "oekofen-org")
INFLUX_BUCKET = os.environ.get("INFLUX_BUCKET", "oekofen")

if not INFLUX_TOKEN:
    print("INFLUX_TOKEN must be set to run this script. It should be an admin token or have bucket/org create rights.")
    raise SystemExit(1)

client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN)
orgs_api = client.organizations_api()
buckets_api = client.buckets_api()

# ensure organization exists
org = None
orgs = orgs_api.get_organizations()
for o in orgs:
    if o.name == INFLUX_ORG:
        org = o
        break

if not org:
    print(f"Creating org '{INFLUX_ORG}'")
    org = orgs_api.create_organization(name=INFLUX_ORG)
else:
    print(f"Found org '{INFLUX_ORG}' (id={org.id})")

# ensure bucket exists
bucket = None
existing = buckets_api.find_buckets().buckets
for b in existing:
    if b.name == INFLUX_BUCKET:
        bucket = b
        break

if not bucket:
    print(f"Creating bucket '{INFLUX_BUCKET}' in org '{INFLUX_ORG}'")
    buckets_api.create_bucket(bucket_name=INFLUX_BUCKET, org_id=org.id)
else:
    print(f"Found bucket '{INFLUX_BUCKET}' (id={bucket.id})")

print("Init checked/created. You can now use INFLUX_URL, INFLUX_TOKEN, INFLUX_ORG and INFLUX_BUCKET in your apps.")


