"""Download aligned WMS preview rasters with provenance; no raw elevation values."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import struct
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BBOX = (389349, 5696604, 391349, 5698604)
LAYERS = {
    "ura": ("wms_nw_uraufnahme", "nw_uraufnahme_rw"),
    "dop": ("wms_nw_dop", "nw_dop_rgb"),
    "nw": ("wms_nw_dgm-schummerung", "nw_dgm-schummerung_pan"),
    "ne": ("wms_nw_dgm-schummerung", "nw_dgm-schummerung_pan_ne"),
}
BASE = "https://www.wms.nrw.de/geobasis/"

def get(service, **params):
    url = BASE + service + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "DenkmalGeoExplorer/0.1"})
    with urllib.request.urlopen(req, timeout=60) as response:
        payload = response.read(32 * 1024 * 1024 + 1)
    if len(payload) > 32 * 1024 * 1024:
        raise ValueError("Response exceeds 32 MiB")
    return url, payload

def png_dimensions(data):
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("Not a PNG: " + repr(data[:180]))
    return struct.unpack(">II", data[16:24])

def run(out, pixels):
    out.mkdir(parents=True, exist_ok=True)
    records = []
    failed = False
    for key, (service, layer) in LAYERS.items():
        record = {"key": key, "service": BASE + service, "layer": layer,
                  "crs": "EPSG:25832", "bbox": BBOX, "pixels": pixels,
                  "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
        try:
            cap_url, cap = get(service, SERVICE="WMS", REQUEST="GetCapabilities", VERSION="1.3.0")
            root = ET.fromstring(cap)
            names = [e.text for e in root.findall(".//{*}Layer/{*}Name")]
            if layer not in names:
                raise ValueError(f"Layer not advertised: {layer}")
            url, data = get(service, SERVICE="WMS", VERSION="1.3.0",
                            REQUEST="GetMap", LAYERS=layer, STYLES="",
                            CRS="EPSG:25832", BBOX=",".join(map(str,BBOX)),
                            WIDTH=pixels, HEIGHT=pixels, FORMAT="image/png")
            if png_dimensions(data) != (pixels, pixels):
                raise ValueError("Unexpected image dimensions")
            (out / (key + ".png")).write_bytes(data)
            res = 2000 / pixels
            (out / (key + ".pgw")).write_text(f"{res}\n0\n0\n{-res}\n{BBOX[0]+res/2}\n{BBOX[3]-res/2}\n")
            record.update(status="image_received", url=url, capabilities=cap_url,
                          sha256=hashlib.sha256(data).hexdigest(),
                          output_m_per_pixel=res)
        except Exception as exc:
            failed = True
            record.update(status="error", error=str(exc))
        records.append(record)
        print(key, record["status"], record.get("error",""), flush=True)
    (out / "manifest.json").write_text(json.dumps(records, indent=2))
    return int(failed)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("data/wms"))
    p.add_argument("--pixels", type=int, default=1000, choices=[512,1000,2000])
    args = p.parse_args()
    raise SystemExit(run(args.out, args.pixels))
