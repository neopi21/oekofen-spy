# Oekofen-Spy (Docker)

Ce dépôt contient maintenant des fichiers pour exécuter Oekofen-Spy dans des conteneurs Docker.

Fichiers ajoutés:
- `Python3/Dockerfile` - image pour exécuter les scripts Python
- `Python3/requirements.txt` - dépendances Python
- `Python3/run.sh` - script d'entrée, supporte boucle si `INTERVAL_SECONDS` défini
- `docker-compose.yml` - compose pour lancer `influxdb` + `oekofen-spy`

Usage rapide:

1. Construire et démarrer les services:

```bash
docker compose up --build -d
```

2. Les logs du service principal:

```bash
docker compose logs -f oekofen-spy
```

Variables d'environnement importantes (dans `docker-compose.yml` ou override):
- `JSON_QUELLE` : URL du chauffe-eau Oekofen (ex: http://192.168.1.50:4321/pass/all)
- `INFLUX_HOST`, `INFLUX_PORT`, `INFLUX_USER`, `INFLUX_PASSWORD`, `INFLUX_DB`
- `INTERVAL_SECONDS` : si défini, le container exécutera le script en boucle avec cet intervalle en secondes (ex: 240 pour 4 minutes)

Notes:
- Le service `influxdb` utilise l'image 1.8 (InfluxDB v1) compatible avec le client Python utilisé par le projet.
- Pour production, adaptez les mots de passe, volumes et sauvegardes.
