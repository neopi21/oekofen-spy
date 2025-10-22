# -*- coding: utf-8 -*-
import io
import sys
import os
import json
import urllib.request
from influxdb import InfluxDBClient
from datetime import datetime
import time

# configuration via environment variables
json_quelle = os.environ.get('JSON_QUELLE', 'http://192.168.200.xxx:4321/pass/all')
host = os.environ.get('INFLUX_HOST', '127.0.0.1')
port = int(os.environ.get('INFLUX_PORT', 8086))
user = os.environ.get('INFLUX_USER', 'pellematic')
password = os.environ.get('INFLUX_PASSWORD', 'smart')
dbname = os.environ.get('INFLUX_DB', 'oekofen')

now = datetime.now()
print(now.strftime("%Y-%m-%d, %H:%M:%S"))

# connect to InfluxDB with retries
def connect_influx(retries=5, delay=2):
    for attempt in range(1, retries+1):
        try:
            client = InfluxDBClient(host, port, user, password, dbname)
            client.ping()
            return client
        except Exception as e:
            print(f"InfluxDB connect attempt {attempt} failed: {e}")
            if attempt == retries:
                raise
            time.sleep(delay)

client = None
try:
    client = connect_influx()
except Exception as e:
    print("ERROR: cannot connect to InfluxDB:", e)
    sys.exit(1)


def eintragen(measurement,name,wert):
    if wert == "":
        wert = " "
    if wert == "true":
        wert = 1
        name = name + "_mod"
    elif wert == "false":
        wert = 0
        name = name + "_mod"
    info = [{"measurement": "oekofen","tags": {"bereich": measurement},"fields": {measurement+"_"+name : wert}}]
    client.write_points(info, time_precision='m')


def num(s):
    try:
        return float(s)
    except Exception:
        return s


def iter_dict(data):
    for key in data:
        if isinstance(data[key], dict):
            bereich = key
            iter_dict(data[key])
            print(str(bereich))
            for attribute, value in data[key].items():
                w = num(value)
                try:
                    if "mode" in str(attribute):
                        w = int(w)
                    elif "_prg" in str(attribute):
                        w = int(w)
                    elif str(attribute)=="L_state":
                        w = int(w)
                    elif "temp_" in str(attribute):
                        w = float(w)/10
                    elif "_temp" in str(attribute):
                        w = float(w)/10
                    elif "ambient" in str(attribute):
                        w = float(w)/10
                    elif "L_tp" in str(attribute):
                        w = float(w)/10
                    elif "L_day" in str(attribute):
                        w = float(w)/10
                    elif "L_yesterday" in str(attribute):
                        w = float(w)/10
                    elif "L_sp" in str(attribute):
                        w = float(w)/10
                    elif str(attribute)=="L_flow":
                        w = float(w)/100
                    elif str(attribute)=="L_pwr":
                        w = float(w)/10
                except Exception:
                    pass
                if "?" in str(w):
                    w = str(w).replace("u?e","usse")
                    w = str(w).replace("?ber","ueber")
                    w = str(w).replace("t?t","taet")
                eintragen(str(key),str(attribute),w)


if len(sys.argv) == 2:
    testfile = io.open(sys.argv[1], encoding='cp1252').read()
    print(sys.argv[1])
    d = json.loads(testfile)
else:
    try:
        response = urllib.request.urlopen(json_quelle, timeout=10)
        mydata = response.read()
        d = json.loads(mydata.decode('cp1252'))
    except Exception as e:
        print(f"Warning: unable to fetch JSON from {json_quelle}: {e}")
        d = None

if d:
    iter_dict(d)
    print("Alle Ökofen-Daten geholt und in InfluxDB -"+dbname+"- abgelegt")
else:
    print("No data to process this run.")

