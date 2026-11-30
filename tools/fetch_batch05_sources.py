#!/usr/bin/env python3
"""Retrieve candidate source bytes and exact-page crops for a bounded research review."""
import hashlib, json, argparse, concurrent.futures
from pathlib import Path
from urllib.request import Request, urlopen
import fitz

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"dist/skill_tests/batch05/source_candidates.json"
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(c,out):
    n=c["case_number"]; d=out/f"Case{n}"; d.mkdir(parents=True,exist_ok=True)
    r={"case_number":n,"title":c["title"],"figure":c["figure"],"rights":c["rights"],"status":"blocked","source_review":"candidate_only","drawing_allowed":False}
    errors=[]
    for url in c["urls"]:
        try:
            req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; academic research source review)"})
            with urlopen(req,timeout=40) as response:
                data=response.read(50_000_001)
            if len(data)>50_000_000 or not data.startswith(b"%PDF-"):
                raise ValueError("not a bounded PDF")
            pdf=d/"source.pdf"; pdf.write_bytes(data)
            with fitz.open(pdf) as doc:
                p=doc[c["page"]]; t=p.get_text()
                # A caption and source page identity are required even if lettering is outlined.
                normalized=" ".join(t.split()).lower()
                if c["figure"].lower() not in normalized:
                    raise ValueError("expected figure caption missing")
                box=p.rect; x0,y0,x1,y1=c["crop"]
                region=fitz.Rect(box.x0+x0*box.width,box.y0+y0*box.height,box.x0+x1*box.width,box.y0+y1*box.height)
                p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(d/"source_page.png")
                im=p.get_pixmap(matrix=fitz.Matrix(4,4),clip=region,alpha=False); crop=d/"source.png"; im.save(crop)
                r.update(status="source_retrieved_crop_requires_visual_confirmation",source_url=url,pdf_sha256=sha(pdf),crop_sha256=sha(crop),page_index_zero_based=c["page"],crop_pdf_points=list(region),crop_dimensions=[im.width,im.height],vector_drawings_in_region=sum(1 for v in p.get_drawings() if v["rect"].intersects(region)),source_text_in_region=p.get_text(clip=region),source_caption_confirmed=True)
            break
        except Exception as e:
            errors.append(str(e)[:300])
    r["retrieval_errors"]=errors
    (d/"receipt.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    return r
def main():
    p=argparse.ArgumentParser();p.add_argument("--out-dir",type=Path,required=True); a=p.parse_args()
    a.out_dir.mkdir(parents=True,exist_ok=True)
    m=json.loads(MANIFEST.read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: rows=list(e.map(lambda c:fetch(c,a.out_dir),m["cases"]))
    (a.out_dir/"receipt.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps([{k:v for k,v in r.items() if k!="source_text_in_region"} for r in rows],indent=2))
    return 0 if all(r["status"]!="blocked" for r in rows) else 1
if __name__=="__main__":raise SystemExit(main())
