#!/usr/bin/env python3
"""Fetch the candidate replacement source without mutating the frozen B04 source manifest."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen
import fitz

URL = "https://aclanthology.org/2024.findings-acl.812.pdf"
PAGE = 3
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    a.out_dir.mkdir(parents=True, exist_ok=True)
    pdf = a.out_dir / "Case42_TCRA_source.pdf"
    with urlopen(Request(URL, headers={"User-Agent": "PPT-Skill-source-audit/1.0"}), timeout=60) as resp:
        data = resp.read(30_000_001)
    if not data.startswith(b"%PDF-") or len(data) > 30_000_000:
        raise ValueError("not a valid bounded PDF response")
    pdf.write_bytes(data)
    with fitz.open(pdf) as doc:
        if len(doc) <= PAGE:
            raise ValueError("source page missing")
        page = doc[PAGE]
        text = page.get_text()
        if "TCRA" not in text or "Figure 1" not in text:
            raise ValueError("expected TCRA figure caption missing")
        # Crop located by the inspected publisher page image, not a generated figure.
        # The full page preview is also retained so bounds can be checked visually.
        r = page.rect
        rect = fitz.Rect(r.x0 + .116*r.width, r.y0 + .080*r.height,
                         r.x0 + .890*r.width, r.y0 + .425*r.height)
        page.get_pixmap(matrix=fitz.Matrix(2,2), alpha=False).save(a.out_dir / "Case42_TCRA_page4.png")
        crop = a.out_dir / "Case42_TCRA_Fig1.png"
        pix = page.get_pixmap(matrix=fitz.Matrix(4,4), clip=rect, alpha=False)
        pix.save(crop)
        receipt = {
            "case_number":42, "candidate_id":"CASE42_TCRA_FIG1", "source_url":URL,
            "doi":"10.18653/v1/2024.findings-acl.812", "page_index_zero_based":PAGE,
            "pdf_sha256":digest(pdf), "crop_sha256":digest(crop),
            "crop_pdf_points":list(rect), "crop_dimensions":[pix.width,pix.height],
            "status":"candidate_source_retrieved_crop_pending_visual_confirmation",
            "production_drawing_allowed":False, "next_batch_allowed":False
        }
        (a.out_dir/"Case42_TCRA_source_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
        print(json.dumps(receipt,indent=2))
if __name__ == "__main__":
    main()
