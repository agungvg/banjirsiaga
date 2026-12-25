# BanjirSiaga — Proof-of-Concept Report

## What was actually run (2026-12-25)
1. **Fetched real data:** `src/fetch_open_meteo.py` → Open-Meteo Forecast API, 12 cities, hourly precipitation/rain/temp/humidity, past 30d + forecast 7d = **10,656 rows**. Rate-limit (429) handled with backoff + per-city cache. Provenance: `data/PROVENANCE.json`.
2. **Ingested into real ClickHouse:** chdb 4.6.0, engine **ClickHouse 26.12.1.1**. `clickhouse/schema.sql` creates MergeTree `banjirsiaga.rain_hourly` (PARTITION BY month, ORDER BY city,ts) + SummingMergeTree daily MV.
3. **Queries executed** (`clickhouse/queries.sql`, timings in `docs/evidence.json`):
   - Q1 72h past/next accumulation per city — ~18 ms
   - Q4 daily series — ~8 ms · Q5 hour-of-day pattern — ~6 ms
4. **Result:** Medan ORANYE 80.9 mm next-72h (111.4 mm/7d, 532 mm past 30d); Pontianak 64.4, Palembang 60.5, Yogyakarta 47.6, Jakarta 43.3 mm (KUNING); Bandung/Manado HIJAU.
5. **Surfaces:** mobile web dashboard (screenshot in README), CLI (`src/cli.py`), MCP-style stdio tools (`city_risk`, `ranking`).
6. **Langfuse:** `langfuse/trace.py` produced 3 local traces in Langfuse ingestion shape (city, tier, ClickHouse query ms). Cloud keys not yet set — honest local export.
7. **AWS:** SAM blueprint `aws/template.yaml` (Lambda+S3+EventBridge+Amplify note). **Not deployed** — no AWS account ID yet.
8. **Tests:** 4/4 pass (`tests/test_banjirsiaga.py`: tier boundaries, snapshot integrity, CLI, MCP).

## Limits
- Open-Meteo is model data, not rain gauges; thresholds uncalibrated per basin.
- Snapshot is one fetch; production = hourly Lambda refresh (blueprint ready).
- chdb embedded proves engine/SQL; ClickHouse Cloud is the production home (same SQL).

## Reproduce
```bash
python3 src/fetch_open_meteo.py && pip install chdb && python3 src/analyze_chdb.py
python3 tests/test_banjirsiaga.py && python3 src/cli.py
```
