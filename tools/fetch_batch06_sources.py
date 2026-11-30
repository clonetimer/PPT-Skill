#!/usr/bin/env python3
import argparse, concurrent.futures, hashlib, json, re
from pathlib import Path
from urllib.request import Request,urlopen
import fitz
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(url,limit=50_000_000):
    with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0 academic source review"}),timeout=28) as r:
        b=r.read(limit+1)
    if len(b)>limit:raise ValueError("source too large")
    return b
def crop(p,bounds,dest):
    r=p.rect
    if bounds:
        a,b,c,d=bounds
        r=fitz.Rect(r.x0+r.width*a,r.y0+r.height*b,r.x0+r.width*c,r.y0+r.height*d)
    im=p.get_pixmap(matrix=fitz.Matrix(3,3),clip=r,alpha=False);im.save(dest)
    return {"crop_pdf_points":list(r),"sha256":sha(dest),"dimensions":[im.width,im.height],"vector_drawings":sum(1 for d in p.get_drawings() if d["rect"].intersects(r)),"image_occurrences":sum(1 for b in p.get_image_info() if fitz.Rect(b["bbox"]).intersects(r))}
def process(c,out):
    folder=out/f"Case{c['case_number']}";folder.mkdir(exist_ok=True,parents=True)
    r={"case_number":c["case_number"],"figure":c["figure"],"status":"blocked","errors":[]}
    for url in c["urls"]:
        try:
            b=get(url)
            if not b.startswith(b"%PDF-"):raise ValueError("not PDF")
            pdf=folder/"source.pdf";pdf.write_bytes(b)
            with fitz.open(pdf) as doc:
                p=doc[c["page"]]
                if not re.search(r"figure\s*"+("3" if c["case_number"]==52 else "1" if c["case_number"]==50 else "2")+r"\s*[:.]",p.get_text(),re.I):raise ValueError("caption on expected page absent")
                p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(folder/"page.png")
                r.update(pdf_sha256=sha(pdf),source_url=url,page_index_zero_based=c["page"],primary=crop(p,c["crop"],folder/"source.png"))
                if "detail_page" in c:
                    dp=doc[c["detail_page"]]; dp.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(folder/"detail_page.png")
                    r["detail"]=crop(dp,c["detail_crop"],folder/"detail.png")
                r["status"]="retrieved_crop_pending_visual_verification"
            break
        except Exception as e:r["errors"].append(str(e)[:240])
    if "alternate_figure" in c:
        try:
            f=folder/"author_figure.png";f.write_bytes(get(c["alternate_figure"],10_000_000))
            if not f.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):raise ValueError("not PNG")
            r["author_figure_sha256"]=sha(f)
        except Exception as e:r["errors"].append(str(e)[:240])
    (folder/"receipt.json").write_text(json.dumps(r,indent=2)+"\n")
    return r
def main():
    p=argparse.ArgumentParser();p.add_argument("--out-dir",type=Path,required=True);a=p.parse_args()
    a.out_dir.mkdir(exist_ok=True,parents=True)
    m=json.loads((ROOT/"dist/skill_tests/batch06/source_candidates.json").read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: rows=list(e.map(lambda c:process(c,a.out_dir),m["cases"]))
    (a.out_dir/"receipt.json").write_text(json.dumps(rows,indent=2)+"\n");print(json.dumps(rows,indent=2))
    return 0 if all(r["status"]!="blocked" for r in rows) else 1
if __name__=="__main__":raise SystemExit(main())
