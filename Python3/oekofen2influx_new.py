# -*- coding: utf-8 -*-
import io
import sys
import os
import json
import time
import urllib.request
from influxdb import InfluxDBClient
from datetime import datetime, timedelta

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
interval = int(os.environ.get('SCRIPT_INTERVAL', 60))
isScriptDebug = os.environ.get('SCRIPT_DEBUG', 'false').lower() == 'true'

print(f"Configuration InfluxDB: Host={host}, Port={port}, DB={dbname}")

now = datetime.now()
print(now.strftime("%Y-%m-%d, %H:%M:%S"))

# Connexion à la base de données InfluxDB
client = InfluxDBClient(host, port, user, password, dbname)

def save(measurement, name, wert):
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
    info = [{"measurement": measurement, "tags": {"bereich": measurement}, "fields": {name: wert}}]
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
            print(f"Traitement de la section: '{bereich}'.")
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
                save(str(key), str(attribute), w)

def treatment():
    try:
        print("Récupération des données via l'API")
        response = urllib.request.urlopen(json_quelle)
        mydata = response.read()
        d = json.loads(mydata.decode('cp1252'))

        iter_dict(d)
        print(f"Données enregistrées dans InfluxDB {dbname}")
        print(f"OK.")

    except Exception as e:
        print(f"Erreur: {str(e)}")
        print(f"Il y a eu un problème avec l'accès à l'API Ökofen ou à InfluxDB.")
        sys.exit(1)

if __name__ == "__main__":
    last_run = datetime.min
    while True:
        now = datetime.now()
        if isScriptDebug:
            print(f"[DEBUG] Maintenant: {now}, Dernière exécution: {last_run}")
        if now >= last_run + timedelta(seconds=interval):
            last_run = now
            if isScriptDebug:
                print(f"[DEBUG] Exécution du traitement.")
            treatment()
        else:
            if isScriptDebug:
                print(f"[DEBUG] En attente de la prochaine exécution mod.")
            time.sleep(5)
