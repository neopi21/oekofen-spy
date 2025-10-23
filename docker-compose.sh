#!/bin/bash

# Fonction pour charger un fichier .env s'il existe
load_env_file() {
    if [ -f "$1" ]; then
        echo "Chargement de $1"
        set -a
        source "$1"
        set +a
    fi
}

# Charge les fichiers .env dans l'ordre de priorité
load_env_file .env
load_env_file .env.local
load_env_file ".env.${OEKOFEN_ENV}"
load_env_file ".env.${OEKOFEN_ENV}.local"

# Lance docker-compose avec les variables d'environnement chargées
exec docker compose "$@"