#!/usr/bin/env python3
import concurrent.futures,hashlib,json
from pathlib import Path
from urllib.request import Request,urlopen
import fitz
root=Path("artifacts/batch12");root.mkdir(parents=True,exist_ok=True)
m=json.loads(Path("dist/skill_tests/batch12/source_candidates.json").read_text())
def fetch(c):
 d=root/f"Case{c['case']}";d.mkdir(exist_ok=True)
 r={"case":c["case"],"status":"blocked","errors":[]}
 if "source_url" in c and "source_pdf_sha256" in c:
  r.update(status="verified_manifest_only",url=c["source_url"],pdf_sha256=c["source_pdf_sha256"],figure=c.get("figure"),page_index=c.get("page_index"),source_crop_sha256=c.get("source_crop_sha256"),note="Source bytes and crop were previously retrieved and visually checked; no second network download required.")
  (d/"receipt.json").write_text(json.dumps(r,indent=2));return r
 for url in c["urls"]:
  try:
   with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0 academic research review"}),timeout=30) as f:data=f.read(50_000_001)
   if not data.startswith(b"%PDF-") or len(data)>50_000_000:raise ValueError("invalid PDF")
   pdf=d/"source.pdf";pdf.write_bytes(data)
   with fitz.open(pdf) as doc:
    pages=[]
    for ix in c["pages"]:
     if ix>=len(doc):continue
     pg=doc[ix];text=pg.get_text()
     pg.get_pixmap(matrix=fitz.Matrix(1.6,1.6),alpha=False).save(d/f"page_{ix}.png")
     pages.append({"page":ix,"text":text[:24000],"vector_drawings":len(pg.get_drawings()),"images":len(pg.get_images(full=True))})
    (d/"pages.json").write_text(json.dumps(pages,indent=2,ensure_ascii=False))
   r.update(status="retrieved_pending_figure_scope_review",url=url,pdf_sha256=hashlib.sha256(data).hexdigest(),pages=pages)
   break
  except Exception as e:r["errors"].append(str(e)[:300])
 (d/"receipt.json").write_text(json.dumps(r,indent=2));return r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:rows=list(e.map(fetch,m["cases"]))
(root/"receipt.json").write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
raise SystemExit(0 if all(x["status"]!="blocked" for x in rows) else 1)
