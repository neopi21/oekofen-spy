# -*- coding: utf-8 -*-
# erstellt: Peter Fürle für Python3
# holt Leistungswerte aus den JSON-Daten der Ökofen Pelletheizung
# ein Cronjob startet Skript jede 4 Minuten
# unter der MIT-Lizenz auf https://gitlab.com/p3605/oekofen-spy verfügbar

import io
import sys
import json
import urllib.request #python3
import requests
import os
from datetime import datetime
import time
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

#Wohnhaus Ökofen
json_quelle = os.environ.get("OEKOFEN_API_URL", "http://192.168.200.xxx:4321/pass/all")

# Configure InfluxDB v2 connection from environment
INFLUX_URL = os.environ.get("INFLUX_URL", "http://influxdb:8086")
INFLUX_TOKEN = os.environ.get("INFLUX_TOKEN", "changeme-token")
INFLUX_ORG = os.environ.get("INFLUX_ORG", "my-org")
INFLUX_BUCKET = os.environ.get("INFLUX_BUCKET", "oekofen")

now = datetime.now()
print(now.strftime("%Y-%m-%d, %H:%M:%S"))

# Connect to InfluxDB v2
client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = client.write_api(write_options=SYNCHRONOUS)


#line und json zusammenbauen
def eintragen(measurement, name, wert):
    if wert == "":
        wert = " "
    # booleans/text -> numeric where possible
    if str(wert).lower() == "true":
        wert = 1
        name = name + "_mod"
    elif str(wert).lower() == "false":
        wert = 0
        name = name + "_mod"
    # build point and write to bucket
    try:
        p = Point("oekofen").tag("bereich", str(measurement)).field(str(measurement) + "_" + str(name), wert)
        write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=p)
    except Exception as e:
        print("Write error:", e)
    return

# prüfen ob Wert numerisch sein könnte, sonst String
def num(s):
    try:
        return float(s)
    except ValueError:
        return s


# durch alle Elemente des JSON-Outputs durchgehen, nachbereiten und diese an
# die Funktion zum Eintragen in die Datenbank weitergeben.
def iter_dict(data):
    for key in data:
        if isinstance(data[key], dict):
            #print("Anzahl Paare: "+str(len(d[key])))
            bereich = key
            iter_dict(data[key])
            print(str(bereich))
            for attribute, value in data[key].items():
                w = num(value)
                if "mode" in str(attribute):
                    w = int(w)
                elif "_prg" in str(attribute):
                    w = int(w)
                elif str(attribute)=="L_state":
                    w = int(w)
                elif "temp_" in str(attribute):
                    w = float(w)/10
                    #print(str(attribute)+"  temp_  "+str(w))
                elif "_temp" in str(attribute):
                    w = float(w)/10
                    #print(str(attribute)+"  _temp  "+str(w))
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
                if "?" in str(w): #codierung nachbessern
                    w = str(w).replace("u?e","usse")
                    w = str(w).replace("?ber","ueber")
                    w = str(w).replace("t?t","taet")
                eintragen(str(key),str(attribute),w)


#print(len(sys.argv))

if len(sys.argv) == 2:
    # alternativ aus einem File einlesen
    # Testdaten für erste Anpassung Datensatz
    testfile = io.open(sys.argv[1], encoding='cp1252').read()
    print(sys.argv[1])
    d = json.loads(testfile)
else:
    # Leistungsdaten holen über die API
    import urllib.request
    response = urllib.request.urlopen(json_quelle)
    mydata = response.read()
    d = json.loads(mydata.decode('cp1252'))


# durch alle Elemente gehen
iter_dict(d)

print(f"Alle Ökofen-Daten geholt et stockées dans InfluxDB bucket '{INFLUX_BUCKET}'")
#---------------- alle Werte abgefragt

