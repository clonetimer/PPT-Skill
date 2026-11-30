import concurrent.futures, hashlib, json, re
from pathlib import Path
from urllib.request import Request,urlopen
import fitz
root=Path("artifacts/batch08");root.mkdir(parents=True,exist_ok=True)
manifest=json.loads(Path("dist/skill_tests/batch08/source_candidates.json").read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def crop(doc,p,xy,dest):
    page=doc[p];r=page.rect;a,b,c,d=xy;box=fitz.Rect(r.width*a,r.height*b,r.width*c,r.height*d);im=page.get_pixmap(matrix=fitz.Matrix(4,4),clip=box,alpha=False);im.save(dest);return {"page":p,"crop_points":list(box),"sha256":sha(dest),"size":[im.width,im.height]}
def get(c):
    d=root/f"Case{c['n']}";d.mkdir(exist_ok=True);res={"case":c["n"],"status":"blocked","errors":[]}
    for u in c["urls"]:
        try:
            with urlopen(Request(u,headers={"User-Agent":"Mozilla/5.0 academic research"}),timeout=25) as r:b=r.read(45_000_001)
            if len(b)>45_000_000 or not b.startswith(b"%PDF-"):raise ValueError("invalid PDF")
            pdf=d/"source.pdf";pdf.write_bytes(b)
            with fitz.open(pdf) as doc:
                p=doc[c["page"]];text=p.get_text();print(c["n"],text[:100]);p.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(d/"page.png")
                if c['n']==60 and 'arxiv.org' in u:
                    for ix in range(min(12,len(doc))):
                        doc[ix].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(d/f'fallback_page_{ix}.png')
                res.update(pdf_sha256=sha(pdf),url=u,primary=crop(doc,c["page"],c["crop"],d/"source.png"))
                if "detail_page" in c:res["detail"]=crop(doc,c["detail_page"],c["detail_crop"],d/"detail.png")
                res["status"]="retrieved_pending_crop_confirmation"
            break
        except Exception as e:res["errors"].append(str(e)[:250])
    (d/"receipt.json").write_text(json.dumps(res,indent=2));return res
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:rows=list(e.map(get,manifest["cases"]))
(root/"receipt.json").write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2));raise SystemExit(0 if all(x["status"]!="blocked" for x in rows) else 1)
