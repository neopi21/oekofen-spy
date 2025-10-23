FROM python:3.9-slim

WORKDIR /app

# Installation des dépendances
COPY Python3/requirements.txt .
RUN pip install -r requirements.txt

# Copie des scripts Python
COPY Python3/oekofen2influx_new.py ./

# Configuration par défaut
ENV OEKOFEN_HOST="192.168.200.xxx" \
    OEKOFEN_PORT="4321" \
    OEKOFEN_PASSWORD="pass" \
    INFLUXDB_HOST="influxdb" \
    INFLUXDB_PORT="8086" \
    INFLUXDB_USER="pellematic" \
    INFLUXDB_PASSWORD="smart" \
    INFLUXDB_DATABASE="oekofen"

CMD ["python", "./oekofen2influx.py"]