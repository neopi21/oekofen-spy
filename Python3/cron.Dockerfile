FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    cron bash procps && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY . /app
COPY crontab/oekofen-crontab /etc/cron.d/oekofen-crontab

# install python dependencies
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

RUN chmod 0644 /etc/cron.d/oekofen-crontab \
    && crontab /etc/cron.d/oekofen-crontab

RUN chmod +x /app/run.sh

CMD ["/usr/sbin/cron", "-f"]
