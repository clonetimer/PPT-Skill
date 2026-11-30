#!/usr/bin/env python3
import hashlib,json,concurrent.futures
from pathlib import Path
from urllib.request import Request,urlopen
import fitz
root=Path("artifacts/batch10");root.mkdir(parents=True,exist_ok=True)
m=json.loads(Path("dist/skill_tests/batch10/source_candidates.json").read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(c):
 d=root/f"Case{c['case']}";d.mkdir(exist_ok=True)
 r={"case":c["case"],"status":"blocked","errors":[]}
 for u in c["urls"]:
  try:
   with urlopen(Request(u,headers={"User-Agent":"Mozilla/5.0 academic source review"}),timeout=25) as f:b=f.read(45_000_001)
   if not b.startswith(b"%PDF-") or len(b)>45_000_000:raise ValueError("invalid PDF")
   pdf=d/"source.pdf";pdf.write_bytes(b)
   regions=[]
   with fitz.open(pdf) as doc:
    for ix,fig in enumerate(c["figures"]):
     pg=doc[fig["page"]];rect=pg.rect
     pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(d/f"page_{fig['page']}.png")
     if fig["region"]:
      x0,y0,x1,y1=fig["region"];rect=fitz.Rect(rect.width*x0,rect.height*y0,rect.width*x1,rect.height*y1)
     crop=d/f"source_{ix}.png";pg.get_pixmap(matrix=fitz.Matrix(4,4),clip=rect,alpha=False).save(crop)
     regions.append({"figure":fig["figure"],"page":fig["page"],"crop_points":list(rect),"sha256":sha(crop)})
   r.update(status="retrieved_pending_crop_confirmation",url=u,pdf_sha256=sha(pdf),regions=regions)
   break
  except Exception as e:r["errors"].append(str(e)[:250])
 (d/"receipt.json").write_text(json.dumps(r,indent=2));return r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:rows=list(e.map(fetch,m["cases"]))
(root/"receipt.json").write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
raise SystemExit(0 if all(x["status"]!="blocked" for x in rows) else 1)
