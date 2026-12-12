"""Validate research records and project verified reference locations to UTM32N."""
import json
from pathlib import Path
from pyproj import Transformer
src=json.loads(Path("research/catalog.json").read_text())
records=src["records"]; ids=set(); transform=Transformer.from_crs(4326,25832,always_xy=True)
for r in records:
    assert r["id"] not in ids and r["status"] in ("belegt","lage-offen","hypothese")
    ids.add(r["id"])
    assert r["name"] and r["category"] and r["accuracy"] and r["sources"]
    assert all(s["url"].startswith("https://") and s["locator"] for s in r["sources"])
    if "from" in r or "to" in r: assert r["from"]<=r["to"] and r["yearKind"]
    if r["coords"] is not None:
        assert r["status"]=="belegt"
        x,y=transform.transform(*r["coords"])
        b=src["bboxUTM"];assert b[0]<=x<=b[2] and b[1]<=y<=b[3]
        r["utm"]=[round(x,2),round(y,2)]
    else:r["utm"]=None
out=Path("site/research");out.mkdir(parents=True,exist_ok=True)
(out/"catalog.json").write_text(json.dumps(src,ensure_ascii=False,indent=2))
features=[{"type":"Feature","geometry":{"type":"Point","coordinates":r["coords"]},"properties":{k:v for k,v in r.items() if k not in ("coords","utm")}} for r in records if r["coords"] is not None]
(out/"located.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False,indent=2))
print(f"Research catalog verified: {len(records)} records, {len(features)} mapped reference points")
