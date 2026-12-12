"""Download aligned regional imagery, validate and retain a bounded overview."""
from pathlib import Path
import concurrent.futures
import hashlib
import io
import json
from PIL import Image
from download_wms import get

BBOX=[384000,5694000,394000,5700000]
OUT=Path("site/region")
def image(service,layer,bounds,w,h):
    url,raw=get(service,SERVICE="WMS",VERSION="1.3.0",REQUEST="GetMap",LAYERS=layer,STYLES="",CRS="EPSG:25832",BBOX=",".join(map(str,bounds)),WIDTH=w,HEIGHT=h,FORMAT="image/jpeg")
    with Image.open(io.BytesIO(raw)) as im:
        assert im.format=="JPEG" and im.size==(w,h)
        im.load()
        return im.convert("RGB"),raw,url
def tile(i,j):
    w,s=BBOX[0]+i*2000,BBOX[1]+j*2000
    bounds=[w,s,w+2000,s+2000]
    im,raw,url=image("wms_nw_dop","nw_dop_rgb",bounds,2000,2000)
    name=f"air/dop_{i}_{j}.jpg"
    path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    return i,j,im.resize((400,400),Image.Resampling.LANCZOS),{"file":name,"bbox":bounds,"sha256":hashlib.sha256(raw).hexdigest(),"url":url,"output_m_per_pixel":1}
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    overview=Image.new("RGB",(2000,1200));tiles=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for i,j,im,record in pool.map(lambda p:tile(*p),[(i,j) for i in range(5) for j in range(3)]):
            overview.paste(im,(i*400,(2-j)*400));tiles.append(record)
            print("Aerial tile",i,j,flush=True)
    overview.save(OUT/"dop-overview.jpg",quality=92,optimize=True)
    old,raw,url=image("wms_nw_uraufnahme","nw_uraufnahme_rw",BBOX,2000,1200)
    (OUT/"historic.jpg").write_bytes(raw)
    meta={"bbox":BBOX,"crs":"EPSG:25832","source":"Geobasis NRW","native_resolution":"unverified","overview_m_per_pixel":5,"aerial_tiles":tiles,"historic":{"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"output_m_per_pixel":5}}
    assert len(tiles)==15
    (OUT/"textures.json").write_text(json.dumps(meta,indent=2))
    print("Regional imagery verified: 15 aerial tiles and historical map")
if __name__=="__main__":main()
