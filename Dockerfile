FROM python:3.11-slim

WORKDIR /app

# Install runtime deps
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# copy project
COPY Python3/ ./
COPY requirements.txt ./
COPY run.sh ./

RUN pip install --no-cache-dir -r requirements.txt \
    && chmod +x /app/run.sh

ENV PYTHONUNBUFFERED=1

WORKDIR /app

ENTRYPOINT ["/app/run.sh"]
