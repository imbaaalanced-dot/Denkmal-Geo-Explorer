"""Build a mobile 5 m regional overview from verified 1 m NRW WCS tiles."""
import concurrent.futures
import hashlib
import io
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from PIL import Image
from download_dgm import get

BBOX=[384000,5694000,394000,5700000]
OUT=Path("site/region")
def source(w,s,span):
    url,raw=get({"SERVICE":"WCS","VERSION":"2.0.1","REQUEST":"GetCoverage","COVERAGEID":"nw_dgm","FORMAT":"image/tiff","SUBSETTINGCRS":"EPSG:25832","OUTPUTCRS":"EPSG:25832","SUBSET":[f"x({w},{w+span})",f"y({s},{s+span})"]},100_000_000)
    with MemoryFile(raw) as mem,mem.open() as ds:
        assert ds.crs.to_epsg()==25832 and ds.res==(1,1) and ds.shape==(span,span)
        assert list(ds.bounds)==[w,s,w+span,s+span]
        z=ds.read(1,masked=True).filled(np.nan).astype(np.float32)
    return z,{"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"bbox":[w,s,w+span,s+span],"source_pixel_m":1}
def block(i,j):
    w,s=BBOX[0]+i*2000,BBOX[1]+j*2000
    try:
        z,rec=source(w,s,2000)
        records=[rec]
    except Exception as exc:
        print("2 km request failed; retry 1 km tiles:",exc,flush=True)
        z=np.full((2000,2000),np.nan,np.float32);records=[]
        for a in range(2):
            for b in range(2):
                v,rec=source(w+a*1000,s+b*1000,1000)
                z[(1-b)*1000:(2-b)*1000,a*1000:(a+1)*1000]=v
                records.append(rec)
    # Retain exact 1-m source cells in individually verified, bounded browser tiles.
    tiles=[]
    for a in range(2):
        for b in range(2):
            part=z[(1-b)*1000:(2-b)*1000,a*1000:(a+1)*1000]
            good=np.isfinite(part)
            assert good.mean()>.99
            off=int(np.floor(np.nanmin(part)))
            q=np.full(part.shape,65535,dtype="<u2")
            vals=np.rint((part[good]-off)*100)
            assert vals.min()>=0 and vals.max()<65535
            q[good]=vals.astype("<u2")
            name=f"detail/dgm_{i*2+a}_{j*2+b}.bin"
            path=OUT/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(q.tobytes())
            west,south=w+a*1000,s+b*1000
            tiles.append({"file":name,"bbox":[west,south,west+1000,south+1000],"width":1000,"height":1000,"pixel_m":1,"offset_m":off,"scale_m":.01,"nodata":65535,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    reduced=np.nanmean(z.reshape(400,5,400,5),axis=(1,3))
    print("Regional block",i,j,"valid",int(np.isfinite(reduced).sum()),flush=True)
    return i,j,reduced,records,tiles
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    grid=np.full((1200,2000),np.nan,np.float32)
    records=[]
    detail=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for i,j,z,recs,tiles in pool.map(lambda p:block(*p),[(i,j) for i in range(5) for j in range(3)]):
            grid[(2-j)*400:(3-j)*400,i*400:(i+1)*400]=z
            records.extend(recs)
            detail.extend(tiles)
    valid=np.isfinite(grid)
    assert valid.mean()>.99
    lo,hi=float(np.nanmin(grid)),float(np.nanmax(grid))
    offset=int(np.floor(lo))
    vals=np.rint((grid[valid]-offset)*100)
    assert vals.min()>=0 and vals.max()<65535
    q=np.full(grid.shape,65535,dtype="<u2");q[valid]=vals.astype("<u2")
    (OUT/"height.bin").write_bytes(q.tobytes())
    def paint(arr,lo,hi,palette,name):
        t=np.nan_to_num((arr-lo)/(hi-lo),nan=0).clip(0,1)*(len(palette)-1)
        ix=np.minimum(t.astype(int),len(palette)-2);f=(t-ix)[...,None];p=np.asarray(palette)
        rgb=(p[ix]*(1-f)+p[ix+1]*f).astype(np.uint8)
        Image.fromarray(np.dstack((rgb,np.isfinite(arr).astype(np.uint8)*255))).save(OUT/(name+".png"),optimize=True)
    paint(grid,lo,hi,[[35,73,60],[92,138,84],[198,180,118],[180,124,80],[235,225,209]],"elevation")
    dy,dx=np.gradient(grid,5)
    paint(np.degrees(np.arctan(np.hypot(dx,dy))),0,60,[[48,94,74],[213,200,112],[220,130,66],[144,44,55]],"slope")
    meta={"bbox":BBOX,"crs":"EPSG:25832","width":2000,"height":1200,"pixel_m":5,"source_pixel_m":1,"encoding":"uint16-le","offset_m":offset,"scale_m":.01,"nodata":65535,"valid_cells":int(valid.sum()),"min_m":lo,"max_m":hi,"sha256":hashlib.sha256((OUT/"height.bin").read_bytes()).hexdigest(),"method":"5 x 5 source cells averaged, no interpolation","tiles":records,"source":"Geobasis NRW DGM1"}
    assert len(detail)==60 and len({t["file"] for t in detail})==60
    meta["detail_tiles"]=sorted(detail,key=lambda t:t["file"])
    (OUT/"manifest.json").write_text(json.dumps(meta,indent=2))
    print("Regional DGM verified",lo,hi,meta["valid_cells"],"cells")
if __name__=="__main__":
    main()
