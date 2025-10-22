# -*- coding: utf-8 -*-
# created: adapted for Docker
# initializes InfluxDB database and user for Oekofen-Spy

import os
import sys
import time
from influxdb import InfluxDBClient

# read configuration from environment (works with docker-compose)
host = os.environ.get('INFLUX_HOST', 'influxdb')
port = int(os.environ.get('INFLUX_PORT', 8086))
user = os.environ.get('INFLUX_USER', 'pellematic')
password = os.environ.get('INFLUX_PASSWORD', 'smart')
dbname = os.environ.get('INFLUX_DB', 'oekofen')


def connect_with_retry(retries=6, delay=2):
    for attempt in range(1, retries + 1):
        try:
            client = InfluxDBClient(host=host, port=port)
            # quick ping
            client.ping()
            return client
        except Exception as e:
            print(f"Influx connect attempt {attempt} failed: {e}")
            if attempt == retries:
                raise
            time.sleep(delay)


def main():
    try:
        client = connect_with_retry()
    except Exception as e:
        print("ERROR: cannot connect to InfluxDB:", e)
        sys.exit(1)

    dbs = list(client.get_list_database())
    print("vorhandene Datenbanken bisher:", len(dbs))
    names = [d['name'] for d in dbs]
    for n in names:
        print("gefunden:", n)

    if dbname in names:
        print(f"Sorry, die Datenbank {dbname} existiert schon!")
        return

    # create database
    client.create_database(dbname)
    client.switch_database(dbname)

    try:
        # create a user and grant privileges
        client.create_user(user, password, admin=False)
    except Exception:
        # user may already exist
        pass
    try:
        client.grant_privilege('all', dbname, user)
    except Exception:
        pass

    # create a retention policy to compress data older than 6weeks
    try:
        client.create_retention_policy('6weeks', '6w', 1, default=True)
    except Exception:
        pass

    try:
        client.switch_user(user, password)
    except Exception:
        pass

    print("Version Influx:", client.ping())
    print(f"--> Datenbank {dbname} angelegt")
    print(f"--> User {user} mit Passwort {password} für Oekofen-Spy eingerichtet")
    print("--> Retention policy '6weeks' angelegt")


if __name__ == '__main__':
    main()


