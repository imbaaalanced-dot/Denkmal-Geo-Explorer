"""Regional 5 m residuals plus native 1 m detail relief with neighbor halos."""
import json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from build_relief import residual, multi_hillshade, rgba

OUT=Path("site/region")
PALETTE=[[32,61,126],[84,143,184],[235,233,218],[193,130,68],[114,48,28]]
GRAY=[[20,24,29],[247,246,236]]
def decode(path,m):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==m["sha256"]
    q=np.frombuffer(raw,dtype="<u2").reshape(m["height"],m["width"])
    z=q.astype(np.float32)*m["scale_m"]+m["offset_m"]
    z[q==m["nodata"]]=np.nan
    return z
def main():
    m=json.loads((OUT/"manifest.json").read_text())
    z=decode(OUT/"height.bin",m)
    for name,data,lo,hi,pal in [("relief25",residual(z,5),-2,2,PALETTE),("relief75",residual(z,15),-5,5,PALETTE),("multishade",multi_hillshade(z/5),.25,.85,GRAY)]:
        Image.fromarray(rgba(data,lo,hi,pal)).save(OUT/(name+".png"),optimize=True)
    # 60 tiles, 64 m halo from adjacent 1 m data; no artificial seam smoothing.
    b=m["bbox"];tiles=m["detail_tiles"];index={(int((t["bbox"][0]-b[0])/1000),int((t["bbox"][1]-b[1])/1000)):t for t in tiles}
    assert len(index)==60
    # Memory cap: decode each tile into one 240 MB full grid on CI, not in browser.
    full=np.full((6000,10000),np.nan,np.float32)
    for (i,j),t in index.items():
        full[(5-j)*1000:(6-j)*1000,i*1000:(i+1)*1000]=decode(OUT/t["file"],t)
    halo=64
    padded=np.pad(full,halo,constant_values=np.nan)
    del full
    detail=[]
    for (i,j),t in sorted(index.items()):
        r,c=(5-j)*1000,i*1000
        area=padded[r:r+1000+2*halo,c:c+1000+2*halo]
        rec={"bbox":t["bbox"],"source_height_sha256":t["sha256"]}
        for key,sigma,limit in [("relief5",5,1),("relief15",15,2)]:
            data=residual(area,sigma)[halo:halo+1000,halo:halo+1000]
            filename=f"relief/{key}_{i}_{j}.png";path=OUT/filename;path.parent.mkdir(parents=True,exist_ok=True)
            Image.fromarray(rgba(data,-limit,limit,PALETTE)).save(path,optimize=True)
            rec[key]={"file":filename,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"valid_cells":int(np.isfinite(data).sum())}
        detail.append(rec)
        print("Relief tile",i,j,flush=True)
    meta={"bbox":b,"crs":"EPSG:25832","overview_pixel_m":5,"detail_pixel_m":1,"method":"Gaussian residual, not archaeological detection; neighbor halo 64 m","detail_tiles":detail}
    (OUT/"relief.json").write_text(json.dumps(meta,indent=2))
    assert len(detail)==60
    print("Regional relief verified: 3 overview images and 120 detail images")
if __name__=="__main__":main()
