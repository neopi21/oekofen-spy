#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal oekofen2influx collector

This script is intentionally compact: it reads a JSON payload either from a
local test file (if passed as first argument) or from the URL configured in
environment (JSON_QUELLE). It normalizes some values and writes them to an
InfluxDB v1 database using the python-influxdb client.
"""

import io
import sys
import os
import json
import urllib.request
from influxdb import InfluxDBClient
from datetime import datetime
import traceback


JSON_QUELLE = os.environ.get('JSON_QUELLE', 'http://192.168.200.xxx:4321/pass/all')
INFLUX_HOST = os.environ.get('INFLUX_HOST', '127.0.0.1')
INFLUX_PORT = int(os.environ.get('INFLUX_PORT', '8086'))
INFLUX_USER = os.environ.get('INFLUX_USER', 'pellematic')
INFLUX_PASSWORD = os.environ.get('INFLUX_PASSWORD', 'smart')
INFLUX_DB = os.environ.get('INFLUX_DB', 'oekofen')


def now_str():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def connect_client():
    return InfluxDBClient(INFLUX_HOST, INFLUX_PORT, INFLUX_USER, INFLUX_PASSWORD, INFLUX_DB)


def write_point(client, measurement, bereich, field, value):
    point = {
        'measurement': measurement,
        'tags': {'bereich': bereich},
        'fields': {field: value}
    }
    try:
        ok = client.write_points([point], time_precision='m')
        print(f"{now_str()} Wrote: {bereich}.{field}={value} (ok={ok})")
    except Exception:
        print(f"{now_str()} Error writing {bereich}.{field}={value}")
        traceback.print_exc()


def convert_and_write(client, key, attributes):
    for attribute, value in attributes.items():
        v = value
        # try numeric conversion
        try:
            v = float(value)
        except Exception:
            v = value

        try:
            if 'mode' in str(attribute) or '_prg' in str(attribute) or str(attribute) == 'L_state':
                v = int(v)
            elif 'temp_' in str(attribute) or '_temp' in str(attribute) or 'ambient' in str(attribute) or 'L_tp' in str(attribute) or 'L_day' in str(attribute) or 'L_yesterday' in str(attribute) or 'L_sp' in str(attribute):
                v = float(v) / 10
            elif str(attribute) == 'L_flow':
                v = float(v) / 100
            elif str(attribute) == 'L_pwr':
                v = float(v) / 10
        except Exception:
            # keep original
            pass

        if isinstance(v, str) and '?' in v:
            v = v.replace('u?e', 'usse').replace('?ber', 'ueber').replace('t?t', 'taet')

        # field name: <key>_<attribute>
        field_name = f"{key}_{attribute}"
        write_point(client, 'oekofen', key, field_name, v)


def process(data, client):
    for key, val in data.items():
        if isinstance(val, dict):
            convert_and_write(client, key, val)


def main():
    print(now_str(), 'Starting collector')
    client = connect_client()

    try:
        if len(sys.argv) == 2:
            path = sys.argv[1]
            print(now_str(), 'Reading test file', path)
            text = io.open(path, encoding='cp1252').read()
            data = json.loads(text)
        else:
            print(now_str(), 'Fetching', JSON_QUELLE)
            resp = urllib.request.urlopen(JSON_QUELLE, timeout=20)
            raw = resp.read()
            data = json.loads(raw.decode('cp1252'))

        process(data, client)
        print(now_str(), 'Done')
    except Exception:
        print(now_str(), 'Collector error')
        traceback.print_exc()


if __name__ == '__main__':
    main()
    
                            print(f"Alle Ökofen-Daten geholt und in InfluxDB -{INFLUX_DB}- abgelegt")
                        except Exception as e:
                            print(f"Collector error: {e}")
                            traceback.print_exc()


                    if __name__ == '__main__':
                        main()


