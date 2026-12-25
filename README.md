# BanjirSiaga 🌧️

**Flood/rain early warning for Indonesian village staff, RT/RW volunteers, and residents — rain data translated into a colour and a concrete action.**

![BanjirSiaga](assets/screenshot-desktop.png)

Built for **ClickHouse Data for Good** (APAC). Non-technical user first: no charts to interpret, no jargon — a colour (HIJAU/KUNING/ORANYE/MERAH), the millimetres behind it, and what to do next.

> ⚠️ Not an official BMKG warning. Transparent heuristic over Open-Meteo forecast data. For evacuation decisions always follow BMKG & local BPBD.

## Live demo
- Web: https://agungvg.github.io/banjirsiaga/ (GitHub Pages; Vercel deploy attempted 2026-12-25, credential returned 403 — retry after reconnect)
- CLI: `python3 src/cli.py Jakarta`
- MCP-style tools: `python3 src/mcp_server.py` (`city_risk`, `ranking`)

## Real data, real ClickHouse
- **Source:** Open-Meteo Forecast API (free, CC BY 4.0) — hourly precipitation, 30 days past + 7 days forecast, 12 Indonesian cities. Snapshot + provenance: `data/rain_hourly.csv`, `data/PROVENANCE.json` (10,656 rows, fetched 2026-12-25).
- **Engine:** ClickHouse **26.12.1.1** via [chdb](https://github.com/chdb-io/chdb) (embedded ClickHouse). MergeTree table `banjirsiaga.rain_hourly`, partitioned by month, ordered by `(city, ts_local)` — `clickhouse/schema.sql`.
- **Queries:** 72h accumulation, risk tiers, city ranking, daily series, hour-of-day pattern — `clickhouse/queries.sql`. Measured: 72h ranking query **~18 ms** over 10,656 rows (`docs/evidence.json`). Same SQL runs unchanged on ClickHouse Cloud.
- **Result at snapshot:** Medan ORANYE — 80.9 mm forecast in next 72h; Pontianak 64.4 mm, Palembang 60.5 mm (KUNING).

## Risk tiers (transparent heuristic)
| Next-72h rain | Tier | Action |
|---|---|---|
| ≥150 mm | 🔴 MERAH | Prepare post, check drains/rivers, ready evacuation for riverside residents |
| ≥80 mm | 🟠 ORANYE | Watch river every 3h, clear channels, warn low-lying residents |
| ≥30 mm | 🟡 KUNING | Recheck tomorrow morning, ensure drains unblocked |
| <30 mm | 🟢 HIJAU | No special action, keep daily monitoring |

Thresholds must be calibrated per river basin with BPBD before operational use — stated plainly in the UI.

## Stack (honest state)
- **ClickHouse:** ✅ running (chdb embedded, evidence in `docs/evidence.json`); Cloud-ready SQL.
- **AWS:** 📐 blueprint in `aws/` (EventBridge hourly → Lambda fetch → S3 raw snapshot → ClickHouse Cloud → Amplify hosting). **Not yet deployed** — needs AWS account.
- **Langfuse:** 🔌 integration in `langfuse/trace.py`; traces export locally (`langfuse/traces.local.json`) until cloud keys are set, then same events ship to Langfuse cloud. Every advisory is traceable: city in, tier out, ClickHouse query ms.
- **Web:** static, mobile-first, no framework. `web/index.html` + `web/data.json` (ClickHouse export).

## Run it
```bash
python3 src/fetch_open_meteo.py          # real Open-Meteo snapshot (rate-limit aware, cached)
pip install chdb                          # embedded ClickHouse engine
python3 src/analyze_chdb.py               # ingest MergeTree + queries -> web/data.json
python3 src/cli.py                        # ranking in terminal
python3 tests/test_banjirsiaga.py         # 4 tests
python3 -m http.server --directory web    # dashboard
```

## Attribution
Weather data by [Open-Meteo.com](https://open-meteo.com) (CC BY 4.0). ClickHouse® is a trademark of ClickHouse, Inc.
