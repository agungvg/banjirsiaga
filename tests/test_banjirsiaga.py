import json, pathlib, sys, subprocess
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"src"))
from risk import tier
def test_tiers():
    assert tier(200)["tier"]=="MERAH" and tier(100)["tier"]=="ORANYE"
    assert tier(50)["tier"]=="KUNING" and tier(0)["tier"]=="HIJAU"
    assert tier(150)["tier"]=="MERAH" and tier(80)["tier"]=="ORANYE" and tier(30)["tier"]=="KUNING"
def test_data_snapshot():
    d=json.loads((ROOT/"web"/"data.json").read_text())
    assert d["rows"]>=10000 and len(d["cities"])==12
    assert all(c["next72_mm"]>=0 for c in d["cities"])
    assert d["cities"]==sorted(d["cities"],key=lambda c:-c["next72_mm"])
    prov=json.loads((ROOT/"data"/"PROVENANCE.json").read_text())
    assert prov["rows"]==d["rows"] and "open-meteo" in prov["cities"][0]["url"]
def test_cli():
    out=subprocess.run([sys.executable,str(ROOT/"src"/"cli.py"),"Jakarta"],capture_output=True,text=True)
    assert out.returncode==0 and "Jakarta" in out.stdout and "BMKG" in out.stdout
def test_mcp():
    inp=json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"city_risk","arguments":{"city":"Jakarta"}}})+"\n"
    out=subprocess.run([sys.executable,str(ROOT/"src"/"mcp_server.py")],input=inp,capture_output=True,text=True)
    assert "Jakarta" in out.stdout
if __name__=="__main__":
    for n,f in list(globals().items()):
        if n.startswith("test_"): f(); print("PASS",n)
