#!/usr/bin/env python3
"""Minimal MCP-style stdio JSON-RPC server (tools/list + tools/call) over the
ClickHouse export, so an AI assistant can answer 'kota mana paling rawan banjir?'
Tools: city_risk(city), ranking(). No external deps."""
import json, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
DATA=json.loads((ROOT/"web"/"data.json").read_text())
TOOLS=[{"name":"city_risk","description":"Flood-risk tier + next-72h rain for an Indonesian city","inputSchema":{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}},
       {"name":"ranking","description":"All cities ranked by next-72h forecast rain","inputSchema":{"type":"object","properties":{}}}]
def call(name,args):
    if name=="ranking": return DATA["cities"]
    c=[x for x in DATA["cities"] if x["city"].lower()==args.get("city","").lower()]
    return c[0] if c else {"error":"city not found","known":[x["city"] for x in DATA["cities"]]}
for line in sys.stdin:
    try: req=json.loads(line)
    except Exception: continue
    m=req.get("method"); 
    if m=="tools/list": res={"tools":TOOLS}
    elif m=="tools/call": res={"content":[{"type":"text","text":json.dumps(call(req["params"]["name"],req["params"].get("arguments",{})),ensure_ascii=False)}]}
    elif m=="initialize": res={"protocolVersion":"2024-11-05","serverInfo":{"name":"banjirsiaga","version":"1.0.0"},"capabilities":{"tools":{}}}
    else: res={}
    print(json.dumps({"jsonrpc":"2.0","id":req.get("id"),"result":res}),flush=True)
