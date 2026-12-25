#!/usr/bin/env python3
"""Fetch REAL Open-Meteo rain data for Indonesian cities. No API key needed.
Provenance snapshot written alongside data."""
import json, urllib.request, urllib.parse, datetime, pathlib, csv, sys, time, urllib.error
ROOT=pathlib.Path(__file__).resolve().parent.parent
CITIES=[
 ("Jakarta",-6.2088,106.8456,"DKI Jakarta"),("Surabaya",-7.2575,112.7521,"Jawa Timur"),
 ("Semarang",-6.9667,110.4167,"Jawa Tengah"),("Bandung",-6.9175,107.6191,"Jawa Barat"),
 ("Medan",3.5952,98.6722,"Sumatera Utara"),("Makassar",-5.1477,119.4327,"Sulawesi Selatan"),
 ("Palembang",-2.9761,104.7754,"Sumatera Selatan"),("Banjarmasin",-3.3186,114.5944,"Kalimantan Selatan"),
 ("Pontianak",-0.0263,109.3425,"Kalimantan Barat"),("Yogyakarta",-7.7956,110.3695,"DI Yogyakarta"),
 ("Denpasar",-8.6705,115.2126,"Bali"),("Manado",1.4748,124.8421,"Sulawesi Utara"),
]
def get(url):
    for attempt in range(6):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"BanjirSiaga/1.0 (data-for-good)"})
            with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code!=429 or attempt==5: raise
            wait=15*(attempt+1); print(f"429 rate-limited, retry in {wait}s",flush=True); time.sleep(wait)
def main():
    rows=[]; sources=[]
    fetched=datetime.datetime.now(datetime.timezone.utc).isoformat()
    for name,lat,lon,prov in CITIES:
        q=urllib.parse.urlencode({"latitude":lat,"longitude":lon,
          "hourly":"precipitation,rain,temperature_2m,relative_humidity_2m",
          "past_days":30,"forecast_days":7,"timezone":"Asia/Jakarta"})
        url=f"https://api.open-meteo.com/v1/forecast?{q}"
        cache=ROOT/"data"/"cache"/f"{name}.json"; cache.parent.mkdir(exist_ok=True)
        if cache.exists(): d=json.loads(cache.read_text()); print(name,"cache",flush=True)
        else:
            d=get(url); cache.write_text(json.dumps(d))
        sources.append({"city":name,"url":url,"grid_lat":d.get("latitude"),"grid_lon":d.get("longitude"),"elevation_m":d.get("elevation")})
        h=d["hourly"]; now=datetime.datetime.now().strftime("%Y-%m-%dT%H:00")
        for i,t in enumerate(h["time"]):
            rows.append([name,prov,lat,lon,t,h["precipitation"][i] or 0,h["rain"][i] or 0,
                         h["temperature_2m"][i],h["relative_humidity_2m"][i],
                         "forecast" if t>now else "observed_past",fetched])
        print(name,len(h["time"]),"hours",flush=True); time.sleep(2)
    out=ROOT/"data"/"rain_hourly.csv"
    with open(out,"w",newline="") as f:
        w=csv.writer(f); w.writerow(["city","province","lat","lon","ts_local","precip_mm","rain_mm","temp_c","humidity_pct","kind","fetched_at_utc"]); w.writerows(rows)
    prov_doc={"source":"Open-Meteo Forecast API (free, no key)","fetched_at_utc":fetched,
      "license":"CC BY 4.0 (Open-Meteo) — attribution in README","rows":len(rows),"cities":sources,
      "note":"past_days=30 + forecast_days=7 hourly. kind=forecast for future hours, observed_past otherwise. Model data, not gauge/BMKG official warning."}
    (ROOT/"data"/"PROVENANCE.json").write_text(json.dumps(prov_doc,indent=2))
    print("TOTAL",len(rows),"->",out)
if __name__=="__main__": main()
