-- BanjirSiaga — ClickHouse schema (works on ClickHouse Cloud, clickhouse-local, and chdb embedded engine)
CREATE DATABASE IF NOT EXISTS banjirsiaga;

CREATE TABLE IF NOT EXISTS banjirsiaga.rain_hourly
(
    city          LowCardinality(String),
    province      LowCardinality(String),
    lat           Float64,
    lon           Float64,
    ts_local      DateTime('Asia/Jakarta'),
    precip_mm     Float32,
    rain_mm       Float32,
    temp_c        Nullable(Float32),
    humidity_pct  Nullable(Float32),
    kind          LowCardinality(String),   -- observed_past | forecast
    fetched_at_utc DateTime
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(ts_local)
ORDER BY (city, ts_local);

-- Daily rollup materialized view: the village dashboard reads this, not raw hours.
CREATE MATERIALIZED VIEW IF NOT EXISTS banjirsiaga.rain_daily_mv
ENGINE = SummingMergeTree
PARTITION BY toYYYYMM(day)
ORDER BY (city, day)
AS SELECT
    city,
    toDate(ts_local) AS day,
    sum(precip_mm)   AS precip_mm_day,
    max(precip_mm)   AS peak_hour_mm
FROM banjirsiaga.rain_hourly
GROUP BY city, day;
