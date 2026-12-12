"""Create release package inventory from actual built files; no guessed sizes."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw
S=Path("site")
def record(p):
    p=S/p
    return {"path":p.relative_to(S).as_posix(),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
def package(key,name,description,paths):
    files=[record(p) for p in sorted(set(paths))]
    return {"id":key,"name":name,"description":description,"bytes":sum(f["bytes"] for f in files),"files":files}
def paths(pattern):return [p.relative_to(S).as_posix() for p in S.glob(pattern) if p.is_file()]
def main():
    (S/"icons").mkdir(exist_ok=True)
    for n in (192,512):
        im=Image.new("RGB",(n,n),"#172821");d=ImageDraw.Draw(im);k=n/512
        def poly(points,fill):d.polygon([(round(x*k),round(y*k)) for x,y in points],fill=fill)
        poly([(92,344),(200,180),(265,275),(332,150),(420,344)],"#91ae83")
        poly([(92,344),(205,244),(274,305),(335,224),(420,344)],"#d9bd87")
        d.ellipse((int(232*k),int(107*k),int(280*k),int(155*k)),fill="#e8c989")
        im.save(S/"icons"/f"icon-{n}.png")
    for key in ("nw","ne"):
        shutil.copyfile(Path("data/wms")/(key+".png"),S/"textures"/(key+".png"))
    # Preview manifest provenance is retained for offline map fallbacks.
    shutil.copyfile("data/wms/manifest.json",S/"textures"/"wms-preview.json")
    region=["region/manifest.json","region/height.bin","region/textures.json","region/relief.json","region/dop-overview.jpg","region/historic.jpg","region/elevation.png","region/slope.png","region/relief25.png","region/relief75.png","region/multishade.png"]+paths("region/air/*.jpg")
    pilot=paths("terrain/*")+paths("textures/*")
    lidar=paths("lidar/*")
    packs=[package("region","Ende · Regionalübersicht","60 km²: 5-m-DGM, Luftbilder, Uraufnahme, Regionalrelief, 2D/3D und Quellenkarte. 1-m-Details nur mit Zusatzpaket.",region),package("pilot","Kirchende / Westende · Detailatlas","4 km²: DGM1, Relief, Luftbilder und historische Karte für 2D und 3D.",pilot),package("lidar","LiDAR · drei Stichproben","Messpunkt-Stichproben und Klassifikationen aus Kirchende, Westende und Gedern.",lidar)]
    m=json.loads((S/"region/manifest.json").read_text())
    r=json.loads((S/"region/relief.json").read_text())
    relief={tuple(t["bbox"]):t for t in r["detail_tiles"]}
    for i in range(5):
        for j in range(3):
            west,south=384000+i*2000,5694000+j*2000
            tiles=[t for t in m["detail_tiles"] if west<=t["bbox"][0]<west+2000 and south<=t["bbox"][1]<south+2000]
            assert len(tiles)==4
            files=[]
            for t in tiles:
                files.append("region/"+t["file"])
                files.extend("region/"+relief[tuple(t["bbox"])][k]["file"] for k in ("relief5","relief15"))
            p=package(f"detail-{i}-{j}",f"Detailblock {chr(65+i)}{j+1}","Vier 1-km²-Höhen- und Reliefkacheln; Regionalübersicht erforderlich. An Blockgrenzen ggf. Nachbarpaket laden.",files)
            p.update(bbox=[west,south,west+2000,south+2000],requires=["region"]);packs.append(p)
    meta={"version":"1.0","packages":packs}
    canonical=json.dumps(meta,sort_keys=True,separators=(",",":")).encode()
    meta["revision"]=hashlib.sha256(canonical).hexdigest()[:16]
    (S/"offline-packs.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2))
    print("Offline package inventory:",len(packs),"packages",[(p["id"],p["bytes"]) for p in packs[:3]])
if __name__=="__main__":main()
