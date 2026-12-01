#!/usr/bin/env python3
import concurrent.futures,hashlib,json
from pathlib import Path
from urllib.request import Request,urlopen
import fitz
root=Path("artifacts/batch13");root.mkdir(parents=True,exist_ok=True)
m=json.loads(Path("dist/skill_tests/batch13/source_candidates.json").read_text())
def fetch(c):
 d=root/f"Case{c['case']}";d.mkdir(exist_ok=True)
 r={"case":c["case"],"status":"blocked","errors":[]}
 for url in c["urls"]:
  try:
   with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0 academic source review"}),timeout=35) as f:data=f.read(50_000_001)
   if not data.startswith(b"%PDF-") or len(data)>50_000_000:raise ValueError("invalid PDF")
   pdf=d/"source.pdf";pdf.write_bytes(data)
   with fitz.open(pdf) as doc:
    pages=[]
    for ix in c["pages"]:
     if ix>=len(doc):continue
     pg=doc[ix];txt=pg.get_text()
     pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(d/f"page_{ix}.png")
     pages.append({"page":ix,"text":txt[:22000],"vector_drawings":len(pg.get_drawings()),"image_objects":len(pg.get_images(full=True))})
    (d/"pages.json").write_text(json.dumps(pages,indent=2,ensure_ascii=False))
   r.update(status="retrieved_pending_figure_scope_review",url=url,pdf_sha256=hashlib.sha256(data).hexdigest(),pages=pages)
   break
  except Exception as e:r["errors"].append(str(e)[:250])
 (d/"receipt.json").write_text(json.dumps(r,indent=2));return r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(fetch,m["cases"]))
(root/"receipt.json").write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
raise SystemExit(0 if all(x["status"]!="blocked" for x in rows) else 1)
