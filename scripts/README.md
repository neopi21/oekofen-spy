Write test points and small utilities

scripts/write_test_point.py
- Usage:
  INFLUX_URL=http://localhost:8086 INFLUX_TOKEN=<token> INFLUX_ORG=oekofen-org INFLUX_BUCKET=oekofen python3 scripts/write_test_point.py

This script writes a single Line Protocol point to measurement `oekofen` with field `pe1_L_modulation=20.0`.

Purpose: inject a deterministic test point so you can re-run `scripts/grafana_flux_check.py` and confirm panels that filter for pe1_L_modulation > 10 return data.
