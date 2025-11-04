#!/usr/bin/env python3
"""
Simple script to write a test point into the InfluxDB v2 bucket used by this repo.

Usage (example):
  INFLUX_URL=http://localhost:8086 INFLUX_TOKEN=<token> INFLUX_ORG=oekofen-org INFLUX_BUCKET=oekofen python3 scripts/write_test_point.py

The script tries to use `requests` if available, otherwise falls back to urllib.
It writes a single Line Protocol point to measurement `oekofen` with a sample field
`pe1_L_modulation=20.0` (so dashboards filtering for values >10 should detect it).
"""
import os
import time
import sys


def build_line_protocol():
    # measurement 'oekofen', tag source=test_script, field pe1_L_modulation=20
    ts = int(time.time())
    line = f"oekofen,source=write_test_point pe1_L_modulation=20.0 {ts}"
    return line


def post_via_requests(url, token, org, bucket, line):
    try:
        import requests
    except Exception:
        raise
    params = {"org": org, "bucket": bucket, "precision": "s"}
    headers = {"Authorization": f"Token {token}", "Content-Type": "text/plain; charset=utf-8"}
    resp = requests.post(url.rstrip('/') + "/api/v2/write", params=params, data=line.encode('utf-8'), headers=headers, timeout=10)
    return resp.status_code, resp.text


def post_via_urllib(url, token, org, bucket, line):
    try:
        from urllib import request, parse
    except Exception as e:
        raise
    params = parse.urlencode({"org": org, "bucket": bucket, "precision": "s"})
    write_url = url.rstrip('/') + "/api/v2/write?" + params
    req = request.Request(write_url, data=line.encode('utf-8'), method='POST')
    req.add_header('Authorization', f'Token {token}')
    req.add_header('Content-Type', 'text/plain; charset=utf-8')
    with request.urlopen(req, timeout=10) as resp:
        body = resp.read().decode('utf-8')
        return resp.getcode(), body


def main():
    INFLUX_URL = os.environ.get('INFLUX_URL', 'http://localhost:8086')
    INFLUX_TOKEN = os.environ.get('INFLUX_TOKEN')
    INFLUX_ORG = os.environ.get('INFLUX_ORG', 'oekofen-org')
    INFLUX_BUCKET = os.environ.get('INFLUX_BUCKET', 'oekofen')

    if not INFLUX_TOKEN:
        print('INFLUX_TOKEN is required in environment. Aborting.', file=sys.stderr)
        sys.exit(2)

    line = build_line_protocol()
    print('Will write line protocol:', line)

    # try requests first
    try:
        status, body = post_via_requests(INFLUX_URL, INFLUX_TOKEN, INFLUX_ORG, INFLUX_BUCKET, line)
        print('HTTP response:', status)
        if status >= 200 and status < 300:
            print('Write succeeded via requests.')
            sys.exit(0)
        else:
            print('Write failed via requests:', body, file=sys.stderr)
    except Exception as e:
        print('requests path failed or requests not available:', e)

    # fallback
    try:
        status, body = post_via_urllib(INFLUX_URL, INFLUX_TOKEN, INFLUX_ORG, INFLUX_BUCKET, line)
        print('HTTP response:', status)
        print('Write succeeded via urllib.')
        sys.exit(0)
    except Exception as e:
        print('urllib write failed:', e, file=sys.stderr)
        sys.exit(3)


if __name__ == '__main__':
    main()
