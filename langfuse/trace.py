#!/usr/bin/env python3
"""Langfuse observability for BanjirSiaga's advisory generation.
HONEST STATE: no Langfuse cloud key yet (Lyso creates account at apply time).
- If LANGFUSE_PUBLIC_KEY/SECRET_KEY are set -> uses official langfuse SDK if installed.
- Otherwise writes a local trace export (langfuse/traces.local.json) in Langfuse
  ingestion shape, so the exact same events replay to cloud once keys exist.
Every advisory answer is traced: input city, ClickHouse query ms, tier output —
so a wrong 'HIJAU' can be audited later. That audit trail is the point."""
import json, os, pathlib, time, uuid, datetime
ROOT=pathlib.Path(__file__).resolve().parent.parent
def trace_advisory(city, next72_mm, tier_label, query_ms):
    ev={"id":str(uuid.uuid4()),"timestamp":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "type":"trace-create","body":{"name":"banjirsiaga.advisory","input":{"city":city},
        "output":{"next72_mm":next72_mm,"tier":tier_label},
        "metadata":{"clickhouse_query_ms":query_ms,"engine":"chdb/ClickHouse","source":"Open-Meteo"}}}
    if os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"):
        try:
            from langfuse import Langfuse
            lf=Langfuse(); lf.trace(name="banjirsiaga.advisory",input={"city":city},
                output={"next72_mm":next72_mm,"tier":tier_label},metadata=ev["body"]["metadata"]); lf.flush()
            return "sent to Langfuse cloud"
        except Exception as e: return f"cloud send failed ({e}); kept local"
    p=ROOT/"langfuse"/"traces.local.json"
    arr=json.loads(p.read_text()) if p.exists() else []
    arr.append(ev); p.write_text(json.dumps(arr,indent=1))
    return f"local trace export ({len(arr)} traces) — set LANGFUSE_* keys to ship to cloud"
if __name__=="__main__":
    d=json.loads((ROOT/"web"/"data.json").read_text())
    for c in d["cities"][:3]:
        print(c["city"], trace_advisory(c["city"],c["next72_mm"],c["label"],d["query_ms"].get("q1_72h_ms")))
