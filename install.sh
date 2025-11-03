#!/bin/bash
# This script will install dependencies for the Oekofen Monitoring tool.
# originally created by Konrad https://github.com/creadicted

echo "Ce script était utilisé pour l'installation native. Préférez maintenant docker-compose.
Pour démarrer l'ensemble (InfluxDB v2 + Grafana + collecteurs), copiez .env.example vers .env et lancez :

	docker compose up -d

Les scripts Python attendent les variables d'environnement suivantes : INFLUX_URL, INFLUX_TOKEN, INFLUX_ORG, INFLUX_BUCKET.
Voir .env.example pour les valeurs par défaut.
"

