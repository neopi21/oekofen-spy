# -*- coding: utf-8 -*-
import io
import sys
import os
import json
import urllib.request
from influxdb import InfluxDBClient
from datetime import datetime

# Configuration via les variables d'environnement
oekofen_host = os.environ.get('OEKOFEN_HOST')
oekofen_port = os.environ.get('OEKOFEN_PORT')
oekofen_password = os.environ.get('OEKOFEN_PASSWORD')

print(f"Configuration: Host={oekofen_host}, Port={oekofen_port}")

json_quelle = f"http://{oekofen_host}:{oekofen_port}/{oekofen_password}/all"
print(f"URL de l'API: {json_quelle}")

# Configure InfluxDB connection variables
host = os.environ.get('INFLUXDB_HOST', 'localhost')
port = int(os.environ.get('INFLUXDB_PORT', 8086))
user = os.environ.get('INFLUXDB_USER', 'pellematic')
password = os.environ.get('INFLUXDB_PASSWORD', 'smart')
dbname = os.environ.get('INFLUXDB_DATABASE', 'oekofen')

print(f"Configuration InfluxDB: Host={host}, Port={port}, DB={dbname}")

now = datetime.now()
print(now.strftime("%Y-%m-%d, %H:%M:%S"))

# Connexion à la base de données InfluxDB
client = InfluxDBClient(host, port, user, password, dbname)

def eintragen(measurement, name, wert):
    if wert == "":
        wert = " "
    if wert == "true":
        wert = 1
        name = name + "_mod"
    elif wert == "false":
        wert = 0
        name = name + "_mod"
    info = [{"measurement": "oekofen", "tags": {"bereich": measurement}, "fields": {measurement+"_"+name: wert}}]
    print(f"Enregistrement: {info}")
    client.write_points(info, time_precision='m')
    return

def num(s):
    try:
        return float(s)
    except ValueError:
        return s

def iter_dict(data):
    for key in data:
        if isinstance(data[key], dict):
            bereich = key
            iter_dict(data[key])
            print(f"Traitement de la section: {bereich}")
            for attribute, value in data[key].items():
                w = num(value)
                if any(x in str(attribute) for x in ["mode", "_prg"]) or str(attribute)=="L_state":
                    w = int(w)
                elif any(x in str(attribute) for x in ["temp_", "_temp", "ambient", "L_tp", "L_day", "L_yesterday", "L_sp"]):
                    w = float(w)/10
                elif str(attribute)=="L_flow":
                    w = float(w)/100
                elif str(attribute)=="L_pwr":
                    w = float(w)/10
                if "?" in str(w):
                    w = str(w).replace("u?e","usse").replace("?ber","ueber").replace("t?t","taet")
                eintragen(str(key), str(attribute), w)

try:
    if len(sys.argv) == 2:
        print(f"Lecture du fichier de test: {sys.argv[1]}")
        testfile = io.open(sys.argv[1], encoding='cp1252').read()
        d = json.loads(testfile)
    else:
        print("Récupération des données via l'API")
        response = urllib.request.urlopen(json_quelle)
        mydata = response.read()
        d = json.loads(mydata.decode('cp1252'))

    iter_dict(d)
    print(f"Données enregistrées dans InfluxDB {dbname}")

except Exception as e:
    print(f"Erreur: {str(e)}")
    sys.exit(1)