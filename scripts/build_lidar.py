"""Download three real LAZ tiles, inspect all points, and export bounded samples."""
import datetime,hashlib,json,math,shutil
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlparse
import numpy as np
import laspy
from pyproj import CRS

CAT=Path("data/laz-catalog/manifest.json")
OUT=Path("site/lidar")
RAW=Path("data/laz-raw")
SAMPLE_LIMIT=120000
SITES=[("kirchende","Kirchende",390349,5697604),("gedern","Gedern",385503,5696884),("westende","Westende",389400,5697115)]
BASE="https://www.opengeodata.nrw.de/produkte/geobasis/hm/3dm_l_las/3dm_l_las/"

def select_tile(tiles,x,y):
    matches=[t for t in tiles if t["bbox"][0]<=x<t["bbox"][2] and t["bbox"][1]<=y<t["bbox"][3]]
    if not matches: raise ValueError("No advertised tile for location")
    return sorted(matches,key=lambda t:(t["bbox"][2]-t["bbox"][0],t["file"]))[0]

def download(t):
    url=t["url"]
    if not url.startswith(BASE) or Path(urlparse(url).path).name!=t["file"]:
        raise ValueError("Unexpected source URL")
    RAW.mkdir(parents=True,exist_ok=True)
    path=RAW/t["file"];digest=hashlib.sha256();size=0
    with urlopen(Request(url,headers={"User-Agent":"DenkmalGeoExplorer/0.8"}),timeout=120) as r,path.open("wb") as f:
        while chunk:=r.read(1024*1024):
            size+=len(chunk)
            if size>300_000_000: raise ValueError("LAZ exceeds 300 MB cap")
            digest.update(chunk);f.write(chunk)
    return path,digest.hexdigest(),size

def process(key,name,t):
    path,sha,bytecount=download(t)
    bbox=t["bbox"];counts=np.zeros(256,np.int64);rows=[];seen=0
    with laspy.open(path) as reader:
        h=reader.header
        crs=h.parse_crs()
        horizontal=None
        if crs:
            candidates=crs.sub_crs_list if crs.is_compound else [crs]
            horizontal=next((c.to_epsg() for c in candidates if c.is_projected),None)
            if horizontal!=25832:raise ValueError("Unexpected horizontal CRS: "+str(crs))
        if not (bbox[0]-5<=h.mins[0]<=h.maxs[0]<=bbox[2]+5 and bbox[1]-5<=h.mins[1]<=h.maxs[1]<=bbox[3]+5):
            raise ValueError("LAS extent does not match advertised tile")
        if h.point_count<=0:raise ValueError("Empty point cloud")
        stride=max(1,math.ceil(h.point_count/SAMPLE_LIMIT))
        for p in reader.chunk_iterator(500_000):
            c=np.asarray(p.classification,dtype=np.uint8)
            counts+=np.bincount(c,minlength=256)
            start=(-seen)%stride
            ids=np.arange(start,len(p),stride)
            # Float32 local offsets retain centimetre precision; class preserved as fourth float.
            rows.append(np.column_stack((np.asarray(p.x)[ids]-bbox[0],np.asarray(p.y)[ids]-bbox[1],np.asarray(p.z)[ids],c[ids])).astype("<f4"))
            seen+=len(p)
        if seen!=h.point_count or counts.sum()!=seen:raise ValueError("Point count mismatch")
        sample=np.concatenate(rows)
        if not 0<len(sample)<=SAMPLE_LIMIT or not np.isfinite(sample).all():raise ValueError("Invalid sample")
        if np.any(sample[:,0]<-5) or np.any(sample[:,0]>bbox[2]-bbox[0]+5) or np.any(sample[:,1]<-5) or np.any(sample[:,1]>bbox[3]-bbox[1]+5):raise ValueError("Sample extent mismatch")
        out=OUT/(key+".bin");out.write_bytes(sample.tobytes())
        rec={"id":key,"name":name,"bbox":bbox,"file":out.name,"sample_count":len(sample),"point_count":int(seen),"stride":stride,"classes":{str(i):int(n) for i,n in enumerate(counts) if n},"sample_classes":{str(i):int(n) for i,n in enumerate(np.bincount(sample[:,3].astype(int),minlength=256)) if n},"z_min":float(h.mins[2]),"z_max":float(h.maxs[2]),"source_file":t["file"],"source_url":t["url"],"source_sha256":sha,"source_bytes":bytecount,"sample_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"header_crs":str(crs) if crs else None,"horizontal_epsg":horizontal,"crs_status":"header_verified" if horizontal==25832 else "header_missing_extent_checked","point_format":h.point_format.id,"las_version":str(h.version),"encoding":"float32-le x-local,y-local,z,class"}
    path.unlink()
    print(name,seen,"points;",len(sample),"sample;",rec["classes"],flush=True)
    return rec

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cat=json.loads(CAT.read_text())
    assert cat["status"]=="cataloged"
    records=[];errors=[]
    for key,name,x,y in SITES:
        try:records.append(process(key,name,select_tile(cat["tiles"],x,y)))
        except Exception as e:
            errors.append({"id":key,"error":str(e)})
            print("LAZ ERROR",key,e,flush=True)
    report={"source":"Geobasis NRW 3D-Messdaten","license":"https://www.govdata.de/dl-de/zero-2-0","catalog_count":len(cat["tiles"]),"retrieved_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"samples":records,"errors":errors,"status":"complete" if len(records)==len(SITES) else "partial" if records else "unavailable"}
    (OUT/"manifest.json").write_text(json.dumps(report,indent=2))
    print("LiDAR sample build:",report["status"],len(records),"verified point streams",flush=True)
    if not records:raise SystemExit(1)
if __name__=="__main__":main()
