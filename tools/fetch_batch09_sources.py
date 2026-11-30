import hashlib,json,concurrent.futures
from pathlib import Path
from urllib.request import Request,urlopen
import fitz
root=Path("artifacts/batch09");root.mkdir(parents=True,exist_ok=True)
m=json.loads(Path("dist/skill_tests/batch09/source_candidates.json").read_text())
def fetch(c):
 d=root/f"Case{c['case']}";d.mkdir(exist_ok=True)
 r={"case":c["case"],"status":"blocked","errors":[]}
 for u in [c["url"]]+([c["fallback"]] if "fallback" in c else []):
  try:
   with urlopen(Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=30) as f:b=f.read(45_000_001)
   if not b.startswith(b"%PDF-") or len(b)>45_000_000:raise ValueError("invalid PDF")
   p=d/"source.pdf";p.write_bytes(b)
   with fitz.open(p) as doc:
    candidates=[]
    for ix in range(min(len(doc),15)):
     text=doc[ix].get_text()
     if c["page"] is None or ix in range(max(0,c["page"]-1),c["page"]+2):
      candidates.append({"page":ix,"text":text[:12000]})
      doc[ix].get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(d/f"page_{ix}.png")
    (d/"pages.json").write_text(json.dumps(candidates,indent=2,ensure_ascii=False))
   r.update(status="retrieved_pending_exact_crop",url=u,pdf_sha256=hashlib.sha256(b).hexdigest())
   break
  except Exception as e:r["errors"].append(str(e)[:250])
 (d/"receipt.json").write_text(json.dumps(r,indent=2));return r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:rows=list(e.map(fetch,m["cases"]))
(root/"receipt.json").write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
raise SystemExit(0 if all(x["status"]!="blocked" for x in rows) else 1)
