# Synthèse pour agents IA — projet oekofen-spy

## Objectif général
Ce dépôt collecte et visualise des données d'une chaudière Pellematic (capteurs, états, consommation...). L'objectif principal traité ici : migrer la pile vers InfluxDB v2, dockeriser l'ensemble (docker-compose), importer CSV locaux, exécuter la collecte toutes les 60s, et fournir des dashboards Grafana compatibles avec InfluxDB v2.

## Cahier des charges (extrait orienté agents IA)
- Migrer les scripts Python et l’import CSV pour écrire dans InfluxDB v2 (token, org, bucket).
- Dockeriser l’ensemble avec `docker-compose` : services minimum = influxdb, grafana, collector, csv-importer.
- Les collectors/cron doivent poller / écrire toutes les 60s (ou être lancés dans une boucle attendue toutes les 60s).
- Fournir un service additionnel `csv-importer` qui lit les fichiers du dossier `./csv` et écrit dans le même bucket Influx (`oekofen`).
- Grafana provisionnée par fichiers (datasource + dashboards) pour réinstaller automatiquement la configuration.
- Traduire les dashboards en français (titres, légendes, mappings) et convertir toute requête InfluxQL en Flux (pérenne pour InfluxDB v2).
- Chaque modification significative doit être committée avec un message git explicite.

## Contraintes et exigences
- Ne pas exposer de tokens secrets dans le dépôt. Utiliser variables d’environnement ou docker secrets (recommandé pour production).
- Les dashboards doivent utiliser un UID de datasource stable (par ex. `oekofen-influx`) pour que la provisioning soit reproductible.
- Flux doit être utilisé dans Grafana (jsonData.version: "Flux") pour compatibilité InfluxDB v2.
- Minimiser les hypothèses sur noms de measurement/field: vérifier que les noms utilisés dans les dashboards correspondent à ceux écrits par les collectors (sensible à la casse).
- Préférence pour une solution « pérenne » : convertir les panels à Flux et utiliser provisioning avec uid fixe plutôt que bricoler des placeholders dynamiques.

## Technologies et artefacts principaux
- InfluxDB v2 (bucket: `oekofen`, org: `oekofen-org`, token: via env VAR `INFLUX_TOKEN`).
- Grafana (provisioning via `provisioning/grafana/datasources/*.yaml` et `provisioning/grafana/dashboards/*.json`).
- Python 3 scripts pour collecte et import CSV (sous `Python3/`): `oekofen2influx.py`, `oekofen_fetch_csv.py`, etc.
- Docker + docker-compose orchestration (fiche `docker-compose.yml` à la racine du repo).
- Dashboards JSON à la racine: `oekofen-spy_dashboard_standard.json` et `oekofen-spy_dashboard_alternative.json`.

## État actuel (dernier état connu)
- Branche active : `feat/influxdb2`.
- Datasource Grafana provisionnée avec UID stable `oekofen-influx` (utilise env vars: `INFLUX_URL`, `INFLUX_TOKEN`, `INFLUX_ORG`, `INFLUX_BUCKET`).
- Toutes les occurrences InfluxQL SELECT -> ont été converties en requêtes Flux dans les deux dashboards principaux. Ces fichiers ont été committés.
- Grafana reprovisionne correctement et renvoie `datasource is working. 3 buckets found` pour `oekofen-influx`.
- Traduction partielle : les titres principaux ont été traduits en français; reste une traduction complète à effectuer (légendes, mappings, descriptions).
- TODO prioritaire restant : vérifier panels qui affichent encore éventuellement "NO DATA" (vérifier que filtres Flux correspondent aux noms de measurement/field/tag utilisés par les collectors).

## Fichiers importants et leur rôle
- `docker-compose.yml` — orchestre services (influxdb, grafana, collector, csv-importer).
- `provisioning/grafana/datasources/influxdb.yaml` — provisioning du datasource Grafana (uid: `oekofen-influx`).
- `provisioning/grafana/dashboards/dashboards.yaml` — provisioning des dashboards JSON.
- `oekofen-spy_dashboard_standard.json`, `oekofen-spy_dashboard_alternative.json` — dashboards Grafana (maintenir sur branche `feat/influxdb2`).
- `Python3/oekofen2influx.py`, `Python3/oekofen_fetch_csv.py` — scripts d’ingestion/collecte.

## Variables d’environnement et endpoints utiles (pour agents)
- INFLUX_URL (ex: `http://influxdb:8086`)
- INFLUX_TOKEN (token avec droits d’écriture/lecture sur `oekofen`)
- INFLUX_ORG (`oekofen-org`)
- INFLUX_BUCKET (`oekofen`)
- Grafana admin (local/dev): `http://localhost:3000` (admin:admin par défaut dans ce setup de dev)

## Actions déjà réalisées (chronologie synthétique)
1. Migration initiale des scripts Python pour InfluxDB v2 (client v2) et ajout d’un entrypoint qui attend la santé d’Influx avant d’écrire.
2. Création du `docker-compose` et des Dockerfile pour services (collector + csv-importer) ; chaque service configurable par env vars.
3. Provisioning Grafana : ajout du datasource uid `oekofen-influx` et exposure des env vars nécessaires.
4. Conversion systématique des requêtes InfluxQL en Flux dans les deux dashboards, commit sur `feat/influxdb2`.
5. Reprovisioning Grafana et vérification via API (`/api/datasources` et `/api/datasources/uid/oekofen-influx/health`).

## Vérifications recommandées (pour l’agent qui continue)
- Lancer une vérification automatisée des panels provisionnés :
  - Parcourir les panels provisionnés via l’API Grafana `/api/dashboards/uid/<uid>` et repérer panels avec `query`/`rawQuery: true`.
  - Pour chaque requête Flux, l’exécuter (via Grafana proxy ou via InfluxDB API) sur la fenêtre temporelle du dashboard (ex: last 12h).
  - Identifier panels qui renvoient `0 points` / `NO DATA` et corriger les filtres (measurement, _field, tag `bereich`, casse).
- Compléter la traduction française dans les deux JSON de dashboard.
- Ajouter un petit test smoke dans CI/local: écrire un point test dans Influx, exécuter une requête Flux pour le lire, vérifier retour.

## Prochaines étapes proposées (prioritaires)
1. Automatiser la vérification des panels (script qui exécute les Flux et produit un rapport: OK / NO DATA). — action recommandée immédiate.
2. Corriger panels problématiques après analyse (ajustements flux). Committer chaque correction.
3. Compléter traduction française des dashboards et committer par zone logique (titres, légendes, mappings).
4. Remplacer tokens en clair par docker secrets et documenter la procédure de déploiement.

## Règles pour les agents IA travaillant sur ce repo
- Toujours mettre à jour la todo-list (fichier de suivi) avant de commencer une tâche multi-étape et committer chaque étape importante.
- Eviter d’ajouter des secrets en clair. Suggérer docker secrets si besoin.
- Préférer modifications non-destructrices (commits atomiques, messages explicites: `fix|feat|docs` + courte description).
- Lors de conversions de requêtes, privilégier Flux avec `from(bucket: "oekofen") |> range(start: $__from, stop: $__to) |> filter(...) |> aggregateWindow(...)` et `map(...)` pour transformations arithmétiques.

---

Fichier généré automatiquement pour faciliter le travail des agents IA et des contributeurs humains. Mettre à jour ce fichier si les contraintes/procédures du projet changent.
