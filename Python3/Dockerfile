FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY Python3 /app/Python3
ENV PYTHONUNBUFFERED=1
CMD ["/bin/sh", "-c", "while true; do python /app/Python3/oekofen2influx.py || true; sleep 60; done"]
