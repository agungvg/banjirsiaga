#!/usr/bin/env python3
"""BanjirSiaga CLI for village/RT staff. Reads web/data.json (ClickHouse export).
Usage: python3 src/cli.py [kota]   e.g. python3 src/cli.py Jakarta"""
import json, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
def main():
    d=json.loads((ROOT/"web"/"data.json").read_text())
    want=sys.argv[1].lower() if len(sys.argv)>1 else None
    print(f"🌧  BanjirSiaga — data {d['fetched_at_utc']} | ClickHouse {d['engine_version']} | {d['rows']} baris")
    print("Bukan peringatan resmi BMKG. Heuristik transparan dari prakiraan Open-Meteo.\n")
    for c in d["cities"]:
        if want and want not in c["city"].lower(): continue
        print(f"{c['label']:24s} {c['city']:12s} 72 jam ke depan: {c['next72_mm']:6.1f} mm | 72 jam lalu: {c['past72_mm']:6.1f} mm | 7 hari: {c['next7d_mm']:6.1f} mm")
        print(f"   → {c['action']}")
if __name__=="__main__": main()
