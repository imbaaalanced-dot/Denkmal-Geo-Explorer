"""Derived terrain visualizations; not archaeological detections."""
from pathlib import Path
import json
import hashlib
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

OUT = Path("site/terrain")

def residual(z, sigma):
    good = np.isfinite(z)
    weights = gaussian_filter(good.astype(np.float32), sigma, mode="constant", cval=0)
    smooth = gaussian_filter(np.where(good,z,0), sigma, mode="constant", cval=0)
    result = np.full(z.shape,np.nan,np.float32)
    np.divide(smooth,weights,out=result,where=weights>0.999)
    result = z-result
    result[~good] = np.nan
    return result

def multi_hillshade(z):
    dy,dx = np.gradient(z)
    norm = np.sqrt(1+dx*dx+dy*dy)
    alt = np.radians(35)
    images = []
    for az in np.arange(0,360,45):
        a=np.radians(az)
        illum=(np.sin(alt)-np.cos(alt)*(dx*np.sin(a)-dy*np.cos(a)))/norm
        images.append(np.clip(illum,0,1))
    # RMS gives positive visibility to illuminated slopes from multiple sides.
    return np.sqrt(np.mean(np.square(images),axis=0))

def skyview(z, radius=30):
    """Approximate isotropic SVF: 16 azimuths, sampled distances, no edge extrapolation."""
    h,w=z.shape
    result=np.zeros_like(z)
    valid=np.isfinite(z)
    dist=[1,2,3,5,8,12,18,24,30]
    padded=np.pad(z,radius,constant_values=np.nan)
    for az in np.arange(0,360,22.5):
        a=np.radians(az)
        horizon=np.zeros_like(z)
        seen=set()
        for d in dist:
            if d>radius: continue
            dr,dc=int(round(d*np.cos(a))),int(round(d*np.sin(a)))
            if (dr,dc) in seen or (dr,dc)==(0,0): continue
            seen.add((dr,dc))
            neighbor=padded[radius+dr:radius+dr+h,radius+dc:radius+dc+w]
            valid &= np.isfinite(neighbor)
            delta=np.divide(neighbor-z,np.hypot(dr,dc))
            horizon=np.maximum(horizon,np.nan_to_num(delta,nan=0))
        result += 1/(1+horizon*horizon)
    result/=16
    result[~valid]=np.nan
    return result

def rgba(z, lo, hi, palette):
    t=np.nan_to_num((z-lo)/(hi-lo),nan=0).clip(0,1)*(len(palette)-1)
    i=np.minimum(t.astype(int),len(palette)-2)
    f=(t-i)[...,None]
    p=np.asarray(palette,np.float32)
    return np.dstack(((p[i]*(1-f)+p[i+1]*f).astype(np.uint8),np.isfinite(z).astype(np.uint8)*255))

def main():
    m=json.loads((OUT/"manifest.json").read_text())
    q=np.fromfile(OUT/"height.bin",dtype="<u2").reshape(m["height"],m["width"])
    z=q.astype(np.float32)*m["scale_m"]+m["offset_m"]
    z[q==m["nodata"]]=np.nan
    products={}
    diverge=[[32,61,126],[84,143,184],[235,233,218],[193,130,68],[114,48,28]]
    gray=[[20,24,29],[247,246,236]]
    def add(key,arr,lo,hi,palette,description):
        assert np.isfinite(arr).sum()>arr.size*.85
        path=OUT/(key+".png")
        Image.fromarray(rgba(arr,lo,hi,palette)).save(path,optimize=True)
        with Image.open(path) as im: assert im.size==(m["width"],m["height"])
        products[key]={"description":description,"display_range":[lo,hi],"min":float(np.nanmin(arr)),"max":float(np.nanmax(arr)),"valid_cells":int(np.isfinite(arr).sum()),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
    add("relief5",residual(z,5),-1,1,diverge,"Gaussian residual sigma 5 m; negative = depression relative to smoothed surface")
    add("relief15",residual(z,15),-2,2,diverge,"Gaussian residual sigma 15 m; negative = depression relative to smoothed surface")
    add("multishade",multi_hillshade(z),.25,.85,gray,"RMS illumination from 8 directions, sun altitude 35 degrees")
    add("svf",skyview(z),.65,1,gray,"Approximate sky-view factor, 16 directions, sampled distances 1–30 m, masked edges")
    m["relief_products"]=products
    (OUT/"manifest.json").write_text(json.dumps(m,indent=2))
    print("Relief products verified:",json.dumps(products))
if __name__=="__main__":
    main()
