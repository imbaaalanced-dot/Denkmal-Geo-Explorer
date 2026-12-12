"""Verify downloaded imagery and publish a bounded texture atlas."""
import hashlib
import json
from pathlib import Path
import shutil
from PIL import Image

BBOX=[389349,5696604,391349,5698604]
OUT=Path("site/textures")
DOP=Path("data/dop-detail")
WMS=Path("data/wms")

def check(path,sha,size):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    with Image.open(path) as im:
        assert im.size==size
        im.verify()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    m=json.loads((DOP/"manifest.json").read_text())
    assert m["status"]=="complete" and m["crs"]=="EPSG:25832" and m["bbox"]==BBOX and len(m["tiles"])==16
    overview=Image.new("RGB",(2048,2048))
    covered=set()
    for tile in m["tiles"]:
        w,s,e,n=tile["bbox"]
        assert (e-w,n-s)==(500,500)
        i,j=(w-BBOX[0])//500,(s-BBOX[1])//500
        assert w==BBOX[0]+i*500 and s==BBOX[1]+j*500 and i in range(4) and j in range(4) and (i,j) not in covered
        assert tile["file"]==f"dop_{i}_{j}.jpg"
        covered.add((i,j))
        path=DOP/tile["file"]
        check(path,tile["sha256"],(2500,2500))
        with Image.open(path) as im:
            overview.paste(im.convert("RGB").resize((512,512),Image.Resampling.LANCZOS),(i*512,(3-j)*512))
        shutil.copyfile(path,OUT/path.name)
    overview.save(OUT/"dop-overview.jpg",quality=92,optimize=True)
    old=next(x for x in json.loads((WMS/"manifest.json").read_text()) if x["key"]=="ura")
    assert old["status"]=="image_received" and old["bbox"]==BBOX and old["crs"]=="EPSG:25832"
    check(WMS/"ura.png",old["sha256"],(old["pixels"],old["pixels"]))
    shutil.copyfile(WMS/"ura.png",OUT/"historic.png")
    result={"bbox":BBOX,"crs":"EPSG:25832","source":"Geobasis NRW","dop_output_m_per_pixel":m["output_m_per_pixel"],"native_resolution":"unverified","overview_pixels":2048,"historic_pixels":old["pixels"],"historic_source":old,"dop_source":m,"tiles":m["tiles"]}
    (OUT/"manifest.json").write_text(json.dumps(result,indent=2))
    print("Verified 16 aerial tiles, aligned 2048 px mosaic, and historic texture.")
if __name__=="__main__":
    main()
