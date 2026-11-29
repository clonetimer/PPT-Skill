#!/usr/bin/env python3
"""Fetch and verify the CC BY 4.0 source crop for R2-HO-33."""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

import fitz

SOURCE_URL = "https://ojs.istp-press.com/dmd/article/download/832/610/6864"
EXPECTED_PDF_SHA256 = "77d5c66aaf3cababbe1580d024fb398b4c2ef2d5b1d16733832af776f42f753b"
EXPECTED_CROP_SHA256 = "99e4f6c6f5c2e97a66b3e4bbacba42d17d7b972292c5d7c4b0f2e546305537d6"
IMAGE_XREF = 14
EXPECTED_SIZE = (2198, 1192)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "PPT-Skill-R2-Heldout/1.0 (source verification; CC BY 4.0)"},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        pdf_bytes = response.read()

    pdf_hash = sha256(pdf_bytes)
    if pdf_hash != EXPECTED_PDF_SHA256:
        raise SystemExit(f"source PDF SHA-256 mismatch: {pdf_hash}")

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    if len(doc) != 15:
        raise SystemExit(f"unexpected source PDF page count: {len(doc)}")
    image = doc.extract_image(IMAGE_XREF)
    crop_bytes = image["image"]
    crop_hash = sha256(crop_bytes)
    if crop_hash != EXPECTED_CROP_SHA256:
        raise SystemExit(f"source figure crop SHA-256 mismatch: {crop_hash}")
    if (image["width"], image["height"]) != EXPECTED_SIZE:
        raise SystemExit(f"unexpected source figure dimensions: {image['width']}x{image['height']}")
    if image["ext"] != "jpeg":
        raise SystemExit(f"unexpected source image format: {image['ext']}")

    crop_path = args.out_dir / "large_models_phm_figure1.jpeg"
    crop_path.write_bytes(crop_bytes)
    metadata = {
        "source_url": SOURCE_URL,
        "source_pdf_sha256": pdf_hash,
        "source_crop_sha256": crop_hash,
        "source_pdf_pages": len(doc),
        "pdf_page_index_zero_based": 1,
        "printed_page": 77,
        "figure_number": 1,
        "image_xref": IMAGE_XREF,
        "image_dimensions": list(EXPECTED_SIZE),
        "image_bbox_pdf_points": [71.5, 66.4, 523.7, 311.7],
        "license": "CC BY 4.0",
        "crop_file": crop_path.name,
    }
    (args.out_dir / "source_fetch_receipt.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
