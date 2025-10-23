FROM python:3.11-slim

WORKDIR /app

# system deps for potential packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# copy application
COPY . /app

# python dependencies
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

ENV PYTHONUNBUFFERED=1

# ensure run.sh is executable
RUN chmod +x /app/run.sh

CMD ["/app/run.sh"]
