"""Retrieve real NRW elevation coverage and validate the grid with rasterio."""
import datetime
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import rasterio
import numpy as np

BASE = "https://www.wcs.nrw.de/geobasis/wcs_nw_dgm"
BBOX = (389349, 5696604, 391349, 5698604)
OUT = Path("data/dgm")
OUT.mkdir(parents=True, exist_ok=True)

def get(params, limit):
    query = urllib.parse.urlencode(params, doseq=True)
    url = BASE + "?" + query
    req = urllib.request.Request(url, headers={"User-Agent": "DenkmalGeoExplorer/0.2"})
    with urllib.request.urlopen(req, timeout=120) as response:
        payload = response.read(limit + 1)
    if len(payload) > limit:
        raise ValueError("response exceeds limit")
    return url, payload

def main():
    report = {"crs": "EPSG:25832", "bbox": BBOX, "utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        cap_url, cap = get({"SERVICE":"WCS","VERSION":"2.0.1","REQUEST":"GetCapabilities"}, 8_000_000)
        (OUT / "capabilities.xml").write_bytes(cap)
        ids = [e.text for e in ET.fromstring(cap).findall(".//{*}CoverageId")]
        report.update(capabilities=cap_url, advertised=ids)
        if "nw_dgm" not in ids:
            raise ValueError("Expected coverage not advertised: " + repr(ids))
        desc_url, desc = get({"SERVICE":"WCS","VERSION":"2.0.1","REQUEST":"DescribeCoverage","COVERAGEID":"nw_dgm"}, 8_000_000)
        (OUT / "description.xml").write_bytes(desc)
        report["description"] = desc_url
        records = []
        # Four 1-km requests avoid large single-request size limits.
        for ix in range(2):
            for iy in range(2):
                west,south = BBOX[0]+ix*1000,BBOX[1]+iy*1000
                url, raw = get({"SERVICE":"WCS","VERSION":"2.0.1","REQUEST":"GetCoverage","COVERAGEID":"nw_dgm","FORMAT":"image/tiff","SUBSETTINGCRS":"EPSG:25832","OUTPUTCRS":"EPSG:25832","SUBSET":[f"x({west},{west+1000})",f"y({south},{south+1000})"]}, 40_000_000)
                if raw[:4] not in (b"II*\x00",b"MM\x00*"):
                    raise ValueError("Not a GeoTIFF: "+repr(raw[:300]))
                path=OUT / f"dgm_{ix}_{iy}.tif"
                path.write_bytes(raw)
                with rasterio.open(path) as ds:
                    if ds.crs is None or ds.crs.to_epsg()!=25832 or not np.allclose(ds.res,(1,1),atol=.001):
                        raise ValueError(f"Unexpected CRS or resolution: {ds.crs}, {ds.res}")
                    if any(abs(a-b)>1.1 for a,b in zip(ds.bounds,(west,south,west+1000,south+1000))):
                        raise ValueError(f"Unexpected bounds: {ds.bounds}")
                    z=ds.read(1,masked=True)
                    if z.count()==0 or not np.isfinite(z.compressed()).all():
                        raise ValueError("No valid elevations")
                    records.append({"file":path.name,"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"shape":list(z.shape),"bounds":list(ds.bounds),"resolution":list(ds.res),"min":float(z.min()),"max":float(z.max()),"nodata":ds.nodata})
                    report["tiles"]=records
        report["status"]="verified_grid"
    except Exception as e:
        report.update(status="error",error=str(e))
        raise
    finally:
        (OUT/"manifest.json").write_text(json.dumps(report,indent=2))
        print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
