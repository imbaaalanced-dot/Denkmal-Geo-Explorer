"""Build browser terrain products from the verified four DGM1 GeoTIFFs."""
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from PIL import Image

SRC = Path("data/dgm")
OUT = Path("site/terrain")
BBOX = [389349, 5696604, 391349, 5698604]
N = 2000

def main():
    report = json.loads((SRC / "manifest.json").read_text())
    assert report["status"] == "verified_grid" and list(report["bbox"]) == BBOX
    grid = np.full((N, N), np.nan, dtype=np.float32)
    assert len(report["tiles"]) == 4
    for tile in report["tiles"]:
        path = SRC / tile["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == tile["sha256"]
        with rasterio.open(path) as ds:
            assert ds.crs.to_epsg() == 25832 and ds.res == (1,1)
            assert ds.width == ds.height == 1000
            c = round(ds.bounds.left - BBOX[0])
            r = round(BBOX[3] - ds.bounds.top)
            assert c in (0,1000) and r in (0,1000)
            assert list(ds.bounds) == [BBOX[0]+c,BBOX[3]-r-1000,BBOX[0]+c+1000,BBOX[3]-r]
            assert np.isnan(grid[r:r+1000,c:c+1000]).all()
            grid[r:r+1000,c:c+1000] = ds.read(1,masked=True).filled(np.nan)
    valid = np.isfinite(grid)
    assert valid.sum() > N*N*.99
    lo, hi = float(np.nanmin(grid)), float(np.nanmax(grid))
    offset = int(np.floor(lo))
    quant = np.full(grid.shape,65535,dtype="<u2")
    values = np.rint((grid[valid]-offset)*100)
    assert values.min() >= 0 and values.max() < 65535
    quant[valid] = values.astype("<u2")
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"height.bin").write_bytes(quant.tobytes())
    assert (OUT/"height.bin").stat().st_size == N*N*2
    # Hypsometric colour, local slope and 5 m raster contour transitions.
    palette = np.array([[36,74,60],[88,128,73],[184,173,110],[174,116,76],[231,222,204]])
    def paint(t,colors,mask):
        t=np.nan_to_num(t,nan=0).clip(0,1)*(len(colors)-1)
        idx=np.minimum(t.astype(int),len(colors)-2)
        frac=(t-idx)[...,None]
        rgb=(colors[idx]*(1-frac)+colors[idx+1]*frac).astype(np.uint8)
        return np.dstack((rgb,mask.astype(np.uint8)*255))
    Image.fromarray(paint((grid-lo)/(hi-lo),palette,valid)).save(OUT/"elevation.png",optimize=True)
    dy,dx=np.gradient(grid)
    slope=np.degrees(np.arctan(np.hypot(dx,dy)))
    colors=np.array([[48,94,74],[213,200,112],[220,130,66],[144,44,55]])
    Image.fromarray(paint(slope/60,colors,np.isfinite(slope))).save(OUT/"slope.png",optimize=True)
    bands=np.floor(grid/5)
    lines=np.zeros(grid.shape,bool)
    lines[:,1:] |= valid[:,1:] & valid[:,:-1] & (bands[:,1:]!=bands[:,:-1])
    lines[1:,:] |= valid[1:,:] & valid[:-1,:] & (bands[1:,:]!=bands[:-1,:])
    rgba=np.zeros((N,N,4),np.uint8)
    rgba[lines]=[56,38,19,220]
    Image.fromarray(rgba).save(OUT/"contours.png",optimize=True)
    meta={"bbox":BBOX,"crs":"EPSG:25832","width":N,"height":N,"pixel_m":1,"encoding":"uint16-le","offset_m":offset,"scale_m":0.01,"nodata":65535,"min_m":lo,"max_m":hi,"valid_cells":int(valid.sum()),"source":"Geobasis NRW DGM1 (WCS nw_dgm)","retrieved_utc":report["utc"],"tiles":report["tiles"],"sha256":hashlib.sha256((OUT/"height.bin").read_bytes()).hexdigest()}
    (OUT/"manifest.json").write_text(json.dumps(meta,indent=2))
    print("Terrain build verified:",json.dumps({k:v for k,v in meta.items() if k!="tiles"}))
if __name__=="__main__":
    main()
