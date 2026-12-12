"""Download WMS output at 0.2 m/pixel, not a proof of native DOP resolution."""
import concurrent.futures
import datetime
import hashlib
import io
import json
from pathlib import Path
import urllib.parse
import urllib.request
from PIL import Image

BASE="https://www.wms.nrw.de/geobasis/wms_nw_dop"
BBOX=(389349,5696604,391349,5698604)
OUT=Path("data/dop-detail")
OUT.mkdir(parents=True,exist_ok=True)

def tile(i,j):
    w,s=BBOX[0]+500*i,BBOX[1]+500*j
    bounds=(w,s,w+500,s+500)
    query=urllib.parse.urlencode(dict(SERVICE="WMS",VERSION="1.3.0",REQUEST="GetMap",LAYERS="nw_dop_rgb",STYLES="",CRS="EPSG:25832",BBOX=",".join(map(str,bounds)),WIDTH=2500,HEIGHT=2500,FORMAT="image/jpeg"))
    url=BASE+"?"+query
    req=urllib.request.Request(url,headers={"User-Agent":"DenkmalGeoExplorer/0.4"})
    with urllib.request.urlopen(req,timeout=90) as response:
        raw=response.read(20_000_001)
    if len(raw)>20_000_000: raise ValueError("tile exceeds size limit")
    with Image.open(io.BytesIO(raw)) as im:
        if im.size!=(2500,2500) or im.format!="JPEG": raise ValueError("unexpected WMS response")
        im.verify()
    name=f"dop_{i}_{j}"
    (OUT/(name+".jpg")).write_bytes(raw)
    (OUT/(name+".jgw")).write_text(f"0.2\n0\n0\n-0.2\n{w+.1}\n{s+499.9}\n")
    return {"file":name+".jpg","bbox":bounds,"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}

def main():
    report={"crs":"EPSG:25832","bbox":BBOX,"output_m_per_pixel":.2,"native_resolution":"unverified","source":"Geobasis NRW WMS nw_dop_rgb","retrieved_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"tiles":[],"errors":[]}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(tile,i,j):(i,j) for i in range(4) for j in range(4)}
        for f in concurrent.futures.as_completed(futures):
            try:
                record=f.result()
                report["tiles"].append(record)
                print(record["file"],record["bytes"],flush=True)
            except Exception as e:
                report["errors"].append({"tile":futures[f],"error":str(e)})
    report["tiles"].sort(key=lambda t:t["file"])
    report["status"]="complete" if len(report["tiles"])==16 else "incomplete"
    (OUT/"manifest.json").write_text(json.dumps(report,indent=2))
    print(report["status"],len(report["tiles"]),"tiles")
    if report["errors"]: raise SystemExit(1)
if __name__=="__main__":
    main()
