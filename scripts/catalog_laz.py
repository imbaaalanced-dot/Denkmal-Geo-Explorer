"""Catalog advertised LAZ links intersecting historic Ende; never synthesize URLs."""
import json,re,datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlparse,unquote
from urllib.request import urlopen,Request
BASE="https://www.opengeodata.nrw.de/produkte/geobasis/hm/3dm_l_las/3dm_l_las/"
BBOX=[384000,5694000,394000,5700000]
OUT=Path("data/laz-catalog")
class Links(HTMLParser):
    def __init__(self):super().__init__();self.urls=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            href=dict(attrs).get("href")
            if href:self.urls.append(href)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    req=Request(BASE,headers={"User-Agent":"DenkmalGeoExplorer/0.6"})
    with urlopen(req,timeout=120) as r:
        raw=r.read(80_000_001)
    if len(raw)>80_000_000:raise ValueError("directory exceeds cap")
    text=raw.decode("utf-8",errors="replace")
    p=Links();p.feed(text)
    candidates=set(p.urls)|set(re.findall(r'["\x27]([^"\x27\s<>]*\.laz)["\x27]',text,re.I))
    tiles=[]
    for href in candidates:
        u=urljoin(BASE,href)
        if urlparse(u).netloc!=urlparse(BASE).netloc or not urlparse(u).path.startswith(urlparse(BASE).path):continue
        name=unquote(urlparse(u).path.rsplit("/",1)[-1])
        m=re.search(r"(?:^|_)32_(\d{3})_(\d{4})_([12])(?:_|\.|$)",name)
        if not m or not name.lower().endswith(".laz"):continue
        x,y,n=map(int,m.groups());w,s=x*1000,y*1000;span=n*1000
        if w<BBOX[2] and w+span>BBOX[0] and s<BBOX[3] and s+span>BBOX[1]:
            tiles.append({"file":name,"url":u,"bbox":[w,s,w+span,s+span],"status":"listed_not_downloaded"})
    unique={t["url"]:t for t in tiles}
    report={"source":BASE,"bbox":BBOX,"crs":"EPSG:25832","checked_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"cataloged" if unique else "no_matching_links","tiles":sorted(unique.values(),key=lambda t:t["file"]),"note":"Extent inferred from advertised filename; LAS headers and actual points not yet verified."}
    (OUT/"manifest.json").write_text(json.dumps(report,indent=2))
    print(report["status"],len(unique),"advertised regional LAZ files")
    if not unique:raise SystemExit(1)
if __name__=="__main__":main()
