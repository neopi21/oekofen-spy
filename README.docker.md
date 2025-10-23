# Oekofen-Spy Docker

Ce projet permet de surveiller et d'analyser les données d'une chaudière à pellets Oekofen à l'aide de Docker.

## Prérequis

- Docker
- Docker Compose
- Une chaudière Oekofen accessible sur le réseau

## Installation

1. Clonez ce dépôt :
```bash
git clone https://github.com/votre-utilisateur/oekofen-spy.git
cd oekofen-spy
```

2. Configurez vos paramètres dans le fichier `.env` :
```bash
# Modifiez ces valeurs selon votre configuration
OEKOFEN_HOST=192.168.200.xxx
OEKOFEN_PORT=4321
OEKOFEN_PASSWORD=votre_mot_de_passe
```

3. Lancez les conteneurs avec Docker Compose :
```bash
docker compose up -d
```

## Services

L'application se compose de trois services :

1. **InfluxDB** (port 8086)
   - Base de données temporelle pour stocker les mesures
   - Les données sont persistantes grâce au volume Docker

2. **Grafana** (port 3000)
   - Interface de visualisation
   - Accessible sur http://localhost:3000
   - Identifiants par défaut : admin/admin
   - Le tableau de bord est automatiquement importé

3. **Oekofen Collector**
   - Script Python qui collecte les données de la chaudière
   - S'exécute toutes les 4 minutes automatiquement
   - Les logs sont accessibles via `docker compose logs -f oekofen-collector`

## Configuration de Grafana

1. Accédez à Grafana sur http://localhost:3000
2. Connectez-vous avec admin/admin
3. La source de données InfluxDB est configurée automatiquement
4. Le tableau de bord est importé automatiquement

## Sauvegarde

Les données sont stockées dans des volumes Docker :
- `influxdb_data` : données InfluxDB
- `grafana_data` : configuration Grafana

Pour sauvegarder, utilisez la commande :
```bash
docker compose stop
tar czf backup.tar.gz $(docker volume ls -q | grep oekofen)
docker compose start
```

Pour restaurer :
```bash
docker compose down
tar xzf backup.tar.gz
docker compose up -d
```

## Support

En cas de problème :
1. Vérifiez les logs : `docker compose logs -f`
2. Assurez-vous que la chaudière est accessible
3. Vérifiez les paramètres dans le fichier `.env`

## Licence

MIT License