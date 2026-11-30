import concurrent.futures,hashlib,json,re
from pathlib import Path
from urllib.request import Request,urlopen
import fitz
root=Path("artifacts/batch07");root.mkdir(parents=True,exist_ok=True)
m=json.loads(Path("dist/skill_tests/batch07/source_candidates.json").read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(c):
    d=root/f"Case{c['case']}";d.mkdir(exist_ok=True);r={"case":c["case"],"status":"blocked","errors":[]}
    for u in c["urls"]:
        try:
            with urlopen(Request(u,headers={"User-Agent":"Mozilla/5.0 academic research"}),timeout=35) as response:b=response.read(45_000_001)
            if not b.startswith(b"%PDF-") or len(b)>45_000_000:raise ValueError("invalid PDF")
            pdf=d/"source.pdf";pdf.write_bytes(b)
            with fitz.open(pdf) as doc:
                p=doc[c["page"]];t=p.get_text()
                if not re.search(c["figure"].replace(" ",r"\s*"),t,re.I):raise ValueError("expected figure number missing")
                a,b,cx,dy=c["crop"];q=p.rect
                box=fitz.Rect(q.width*a,q.height*b,q.width*cx,q.height*dy)
                p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(d/"page.png")
                pix=p.get_pixmap(matrix=fitz.Matrix(5,5),clip=box,alpha=False);pix.save(d/"source.png")
                r.update(status="retrieved_pending_crop_review",source_url=u,source_pdf_sha256=sha(pdf),source_crop_sha256=sha(d/"source.png"),page_index=c["page"],crop_points=list(box),dimensions=[pix.width,pix.height])
            break
        except Exception as e:r["errors"].append(str(e)[:300])
    (d/"receipt.json").write_text(json.dumps(r,indent=2))
    return r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:rows=list(e.map(fetch,m["cases"]))
(root/"receipt.json").write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
raise SystemExit(0 if all(x["status"]!="blocked" for x in rows) else 1)
