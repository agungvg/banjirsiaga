# BanjirSiaga — Pitch (ClickHouse Data for Good, APAC)

**Problem.** Indonesia floods every rainy season. The people who act first — village staff, RT/RW heads, neighbourhood volunteers — are not data analysts. Forecast data exists, but it arrives as millimetres and model grids, not as "what do we do tonight?"

**Solution.** BanjirSiaga turns hourly rain forecasts into one colour and one action per city: HIJAU/KUNING/ORANYE/MERAH, backed by the exact 72-hour accumulation, in Bahasa Indonesia, readable on a cheap phone.

**Why ClickHouse.** Rain is a time-series firehose: hourly × every village × years. ClickHouse MergeTree + `sumIf` window queries answer "next-72h accumulation per city" in ~18 ms over our 10,656-row snapshot (12 cities × 37 days) and scale unchanged to thousands of villages. Daily rollup materialized view keeps the dashboard instant.

**Data.** Real Open-Meteo hourly precipitation (CC BY 4.0), 30 days past + 7 days forecast, 12 cities, snapshot with full provenance in-repo. At snapshot time Medan was ORANYE (80.9 mm/72h) — a live, checkable claim, not a mock.

**Stack.** ClickHouse (chdb embedded now, Cloud-ready SQL) + AWS blueprint (Lambda hourly fetch → S3 provenance snapshots → ClickHouse Cloud → Amplify) + Langfuse tracing of every advisory so a wrong "HIJAU" can be audited.

**Honesty.** Not a BMKG replacement; thresholds are a transparent starting heuristic to calibrate with BPBD per river basin. AWS/Langfuse cloud are wired but await account keys — local trace export proves the integration shape today.

**Impact path.** RT/RW WhatsApp groups get the morning colour; BPBD calibrates thresholds; adding a village = one coordinate row. Cost stays near-zero on free data + ClickHouse Cloud scale-to-zero.
