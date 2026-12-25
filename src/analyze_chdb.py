#!/usr/bin/env python3
"""Ingest rain_hourly.csv into REAL ClickHouse engine via chdb (embedded),
run queries.sql analytics, export web/data.json + docs/evidence.json with timings.
Run: python3 (venv with chdb) src/analyze_chdb.py   (pip install chdb)
On ClickHouse Cloud the same schema/queries run unchanged (see clickhouse/)."""
import json, pathlib, time, sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"src"))
from risk import tier
SESS=None
try:
    import chdb
    from chdb import session as chdb_session
except ImportError:
    print("chdb not installed: pip install chdb"); raise SystemExit(2)

def q(sql):
    t0=time.perf_counter(); out=SESS.query(sql,"JSON").data(); dt=(time.perf_counter()-t0)*1000
    return json.loads(out)["data"], round(dt,2)

def main():
    global SESS; SESS=chdb_session.Session(str(ROOT/".chdb-data"))
    ver,_=q("SELECT version() AS v"); print("ClickHouse engine version:",ver[0]["v"])
    csv=str(ROOT/"data"/"rain_hourly.csv")
    SESS.query("DROP DATABASE IF EXISTS banjirsiaga")
    schema=(ROOT/"clickhouse"/"schema.sql").read_text()
    for stmt in [s.strip() for s in schema.split(";") if s.strip()]:
        # strip comment lines
        stmt="\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
        if stmt: SESS.query(stmt)
    SESS.query(f"INSERT INTO banjirsiaga.rain_hourly SELECT city,province,lat,lon,ts_local - INTERVAL 7 HOUR,precip_mm,rain_mm,temp_c,humidity_pct,kind,parseDateTimeBestEffort(toString(fetched_at_utc)) FROM file('{csv}','CSVWithNames')")
    n,ms=q("SELECT count() AS n, uniq(city) AS cities, min(ts_local) AS t0, max(ts_local) AS t1 FROM banjirsiaga.rain_hourly")
    print("rows:",n)
    timings={}
    cities, timings["q1_72h_ms"]=q("""SELECT city, province,
      round(sumIf(precip_mm, kind='observed_past' AND ts_local>=now()-INTERVAL 72 HOUR),1) AS past72_mm,
      round(sumIf(precip_mm, kind='forecast' AND ts_local<now()+INTERVAL 72 HOUR),1) AS next72_mm,
      round(sumIf(precip_mm, kind='forecast'),1) AS next7d_mm,
      round(sumIf(precip_mm, kind='observed_past'),1) AS past30d_mm,
      round(max(precip_mm),1) AS peak_hour_mm, countIf(precip_mm>=10) AS heavy_hours
      FROM banjirsiaga.rain_hourly GROUP BY city,province ORDER BY next72_mm DESC""")
    for c in cities: c.update(tier(float(c["next72_mm"])))
    daily, timings["q4_daily_ms"]=q("SELECT city, toString(toDate(ts_local)) AS day, round(sum(precip_mm),1) AS mm FROM banjirsiaga.rain_hourly GROUP BY city,day ORDER BY city,day")
    hourly_pat, timings["q5_hourpattern_ms"]=q("SELECT toHour(ts_local) AS hour_wib, round(avg(precip_mm),3) AS avg_mm, countIf(precip_mm>=5) AS heavy_hits FROM banjirsiaga.rain_hourly GROUP BY hour_wib ORDER BY hour_wib")
    prov=json.loads((ROOT/"data"/"PROVENANCE.json").read_text())
    data={"generated_from":"ClickHouse (chdb embedded engine) over Open-Meteo snapshot",
          "engine_version":ver[0]["v"],"fetched_at_utc":prov["fetched_at_utc"],
          "rows":int(n[0]["n"]),"cities":cities,"daily":daily,"hour_pattern":hourly_pat,"query_ms":timings}
    (ROOT/"web"/"data.json").write_text(json.dumps(data,indent=1))
    (ROOT/"docs"/"evidence.json").write_text(json.dumps({"engine":"chdb (embedded ClickHouse)","version":ver[0]["v"],
      "table":"banjirsiaga.rain_hourly MergeTree PARTITION BY toYYYYMM ORDER BY (city,ts_local)",
      "rows":int(n[0]["n"]),"range":[str(n[0]["t0"]),str(n[0]["t1"])],"query_ms":timings,
      "top_city_next72":cities[0] if cities else None},indent=1))
    print(json.dumps(timings)); print("TOP:",cities[0])
if __name__=="__main__": main()
