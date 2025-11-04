FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY Python3 /app/Python3
COPY Python3/entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh
ENV PYTHONUNBUFFERED=1
CMD ["/bin/sh", "/app/entrypoint.sh"]
