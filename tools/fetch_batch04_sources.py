#!/usr/bin/env python3
"""Fetch B04 source PDFs and produce reviewable figure-crop candidates.

A crop produced here is a candidate until the figure bounds and embedded assets
are manually checked against the publisher page. PDF and crop hashes are separate.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import fitz
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "dist/skill_tests/batch04/B04_source_manifest.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_bytes(url: str) -> tuple[bytes, str]:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; PPT-Skill-B04/1.0; academic source attribution retained)",
            "Accept": "application/pdf,image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read(), response.headers.get("Content-Type", "")


def fetch_pdf(urls: list[str]) -> tuple[bytes, str, list[str]]:
    errors = []
    for url in urls:
        try:
            data, content_type = fetch_bytes(url)
            if data.startswith(b"%PDF-"):
                return data, url, errors
            errors.append(f"{url}: not PDF (content-type={content_type!r})")
        except Exception as exc:
            errors.append(f"{url}: {type(exc).__name__}: {exc}")
    raise RuntimeError("all PDF URLs failed: " + " | ".join(errors))


def fetch_source_figure(urls: list[str], out_dir: Path, case_id: str):
    errors = []
    for url in urls:
        try:
            data, content_type = fetch_bytes(url)
            image = Image.open(io.BytesIO(data))
            image.verify()
            image = Image.open(io.BytesIO(data))
            ext = (image.format or "PNG").lower()
            path = out_dir / f"{case_id}_publisher_figure.{ext}"
            path.write_bytes(data)
            return {
                "path": str(path),
                "sha256": sha256(data),
                "extraction_method": "publisher_or_pmc_original_figure_image_url",
                "source_image_url": url,
                "source_image_dimensions": list(image.size),
                "crop_status": "candidate_unreviewed",
            }
        except Exception as exc:
            errors.append(f"{url}: {type(exc).__name__}: {exc}")
    return None, errors


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def fetch_pmc_metadata(url: str | None):
    if not url:
        return None
    try:
        data, _ = fetch_bytes(url)
        parsed = json.loads(data.decode("utf-8"))
        license_values = []
        def walk(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    if key.lower() in {"license_code", "license", "license_url"} and isinstance(child, (str, int, float)):
                        license_values.append((key, str(child)))
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(parsed)
        return {"metadata_url": url, "metadata_sha256": sha256(data), "license_metadata": license_values}
    except Exception as exc:
        return {"metadata_url": url, "metadata_error": f"{type(exc).__name__}: {exc}"}


def fetch_pmc_figure(xml_url: str | None, figure_number: int, out_dir: Path, case_id: str):
    if not xml_url:
        return None
    errors = []
    try:
        xml_bytes, _ = fetch_bytes(xml_url)
        root = ET.fromstring(xml_bytes)
        wanted = {f"fig{figure_number}", f"f{figure_number}", f"fig-{figure_number}"}
        for fig in root.iter():
            if _local_name(fig.tag) != "fig":
                continue
            fig_id = fig.attrib.get("id", "").lower()
            if fig_id not in wanted:
                continue
            graphics = [node for node in fig.iter() if _local_name(node.tag) in {"graphic", "inline-graphic"}]
            for idx, graphic in enumerate(graphics, start=1):
                href = graphic.attrib.get("{http://www.w3.org/1999/xlink}href") or graphic.attrib.get("href")
                if not href:
                    continue
                image_url = xml_url.rsplit("/", 1)[0] + "/" + href
                data, _ = fetch_bytes(image_url)
                image = Image.open(io.BytesIO(data))
                image.verify()
                image = Image.open(io.BytesIO(data))
                ext = (image.format or "PNG").lower()
                suffix = "" if len(graphics) == 1 else f"_part{idx}"
                path = out_dir / f"{case_id}_pmc_figure{suffix}.{ext}"
                path.write_bytes(data)
                return {
                    "path": str(path),
                    "sha256": sha256(data),
                    "extraction_method": "pmc_oa_cloud_xml_figure_asset",
                    "source_image_url": image_url,
                    "source_image_dimensions": list(image.size),
                    "pmc_xml_sha256": sha256(xml_bytes),
                    "pmc_figure_id": fig_id,
                    "crop_status": "candidate_unreviewed",
                }
        errors.append(f"figure id fig{figure_number} not found in PMC XML")
    except Exception as exc:
        errors.append(f"{type(exc).__name__}: {exc}")
    return None, errors


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def locate_caption(doc: fitz.Document, anchor: str):
    needle = norm(anchor)
    for page_index, page in enumerate(doc):
        page_text = norm(page.get_text("text"))
        if needle in page_text:
            rects = page.search_for(anchor)
            if rects:
                return page_index, min(rects, key=lambda r: (r.y0, r.x0))
            # Text may be split across lines; use the caption block that contains
            # the longest token sequence from the anchor.
            blocks = page.get_text("blocks")
            tokens = [t for t in needle.split(" ") if len(t) > 4]
            candidates = []
            for block in blocks:
                block_text = norm(block[4])
                score = sum(token in block_text for token in tokens)
                if score >= max(2, int(len(tokens) * 0.6)):
                    candidates.append((score, fitz.Rect(block[:4])))
            if candidates:
                return page_index, max(candidates, key=lambda item: item[0])[1]
    return None, None


def extract_candidate(doc: fitz.Document, page_index: int, caption_rect: fitz.Rect, out_dir: Path, case_id: str, manual_bbox=None):
    page = doc[page_index]
    if manual_bbox:
        clip = fitz.Rect(*manual_bbox)
        pix = page.get_pixmap(matrix=fitz.Matrix(4, 4), clip=clip, alpha=False)
        image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        path = out_dir / f"{case_id}_manual_figure_crop_candidate.png"
        image.save(path, format="PNG")
        return {
            "path": str(path),
            "sha256": sha256(path.read_bytes()),
            "extraction_method": "manual_source_page_crop_bbox",
            "image_xref": None,
            "figure_bbox_pdf_points": list(manual_bbox),
            "crop_status": "candidate_unreviewed_manual_bbox",
        }
    candidates = []
    for image_info in page.get_images(full=True):
        xref = image_info[0]
        for rect in page.get_image_rects(xref):
            if rect.width >= 120 and rect.height >= 60 and rect.y1 <= caption_rect.y0 + 4:
                candidates.append((rect.width * rect.height, xref, rect))
    if candidates:
        _, xref, rect = max(candidates, key=lambda item: item[0])
        image_info = doc.extract_image(xref)
        image_bytes = image_info["image"]
        ext = image_info.get("ext", "bin")
        path = out_dir / f"{case_id}_figure_candidate.{ext}"
        path.write_bytes(image_bytes)
        return {
            "path": str(path),
            "sha256": sha256(image_bytes),
            "extraction_method": "largest_embedded_image_xobject_above_caption",
            "image_xref": xref,
            "figure_bbox_pdf_points": [rect.x0, rect.y0, rect.x1, rect.y1],
            "crop_status": "candidate_unreviewed",
        }

    # Vector-only fallback: retain a high-resolution page crop above the caption.
    page_rect = page.rect
    top = max(page_rect.y0, page_rect.y0 + 0.035 * page_rect.height)
    bottom = max(top + 30, caption_rect.y0 - 0.018 * page_rect.height)
    clip = fitz.Rect(
        page_rect.x0 + 0.035 * page_rect.width,
        top,
        page_rect.x1 - 0.035 * page_rect.width,
        min(bottom, page_rect.y1),
    )
    pix = page.get_pixmap(matrix=fitz.Matrix(3.5, 3.5), clip=clip, alpha=False)
    image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    path = out_dir / f"{case_id}_page_crop_candidate.png"
    image.save(path, format="PNG")
    return {
        "path": str(path),
        "sha256": sha256(path.read_bytes()),
        "extraction_method": "high_resolution_page_crop_above_caption",
        "image_xref": None,
        "figure_bbox_pdf_points": [clip.x0, clip.y0, clip.x1, clip.y1],
        "crop_status": "candidate_unreviewed_manual_bounds_required",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    results = []
    failures = []

    for case in manifest["cases"]:
        case_id = case["case_id"]
        case_dir = args.out_dir / case_id
        case_dir.mkdir(parents=True, exist_ok=True)
        record = {
            "case_id": case_id,
            "paper_doi": case["paper"]["doi"],
            "figure_number": case["figure"]["number"],
            "license": case["paper"]["license"],
            "pdf_url": case["paper"]["pdf_url"],
            "fetch_status": "pending",
        }
        pmc_metadata = fetch_pmc_metadata(case["paper"].get("pmc_metadata_url"))
        if pmc_metadata:
            record["pmc_metadata"] = pmc_metadata
        try:
            pdf_urls = [case["paper"]["pdf_url"]] + case.get("paper", {}).get("pdf_fallback_urls", [])
            pdf_bytes, pdf_source_url, pdf_errors = fetch_pdf(pdf_urls)
            pdf_path = case_dir / f"{case_id}_source.pdf"
            pdf_path.write_bytes(pdf_bytes)
            record["source_pdf_path"] = str(pdf_path)
            record["source_pdf_sha256"] = sha256(pdf_bytes)
            record["source_pdf_size_bytes"] = len(pdf_bytes)
            record["source_pdf_download_url"] = pdf_source_url
            record["pdf_fallback_errors"] = pdf_errors

            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            page_index, caption_rect = locate_caption(doc, case["figure"]["caption_anchor"])
            if page_index is None:
                raise ValueError(f"caption anchor not found: {case['figure']['caption_anchor']}")
            manual_page = case["figure"].get("manual_page_index_zero_based")
            if manual_page is not None:
                page_index = manual_page
                # Keep the caption anchor page as evidence, but apply the manually
                # reviewed figure-page index for exact source crop extraction.
                page = doc[page_index]
                caption_rects = page.search_for(case["figure"]["caption_anchor"])
                if caption_rects:
                    caption_rect = min(caption_rects, key=lambda r: (r.y0, r.x0))
            record["page_index_zero_based"] = page_index
            record["page_number_one_based"] = page_index + 1
            record["caption_bbox_pdf_points"] = [
                caption_rect.x0, caption_rect.y0, caption_rect.x1, caption_rect.y1
            ]
            direct_image = fetch_pmc_figure(
                case["paper"].get("pmc_xml_url"), case["figure"]["number"], case_dir, case_id
            )
            if not isinstance(direct_image, dict):
                direct_image = fetch_source_figure(case.get("source_figure_image_urls", []), case_dir, case_id)
            if isinstance(direct_image, dict):
                record.update(direct_image)
                record["page_crop_candidate"] = extract_candidate(
                    doc, page_index, caption_rect, case_dir, case_id,
                    manual_bbox=case["figure"].get("manual_figure_bbox_pdf_points"),
                )
            else:
                crop = extract_candidate(
                    doc, page_index, caption_rect, case_dir, case_id,
                    manual_bbox=case["figure"].get("manual_figure_bbox_pdf_points"),
                )
                record.update(crop)
                record["source_figure_image_url_errors"] = direct_image[1]
            record["fetch_status"] = "source_pdf_and_crop_candidate_created"
            record["manual_review_required"] = True
        except Exception as exc:
            record["error"] = f"{type(exc).__name__}: {exc}"
            direct_image = fetch_pmc_figure(
                case["paper"].get("pmc_xml_url"), case["figure"]["number"], case_dir, case_id
            )
            if not isinstance(direct_image, dict):
                direct_image = fetch_source_figure(case.get("source_figure_image_urls", []), case_dir, case_id)
            if isinstance(direct_image, dict):
                record.update(direct_image)
                record["fetch_status"] = "source_figure_image_available_pdf_missing"
                record["manual_review_required"] = True
            else:
                record["fetch_status"] = "failed"
                record["source_figure_image_url_errors"] = direct_image[1] if isinstance(direct_image, tuple) else []
            failures.append(case_id)
        results.append(record)

    receipt = {
        "schema_version": "batch04-source-receipt.v1",
        "batch_id": manifest["batch_id"],
        "source_count": len(results),
        "successful_count": sum(r["fetch_status"] == "source_pdf_and_crop_candidate_created" for r in results),
        "failed_cases": failures,
        "all_crops_require_manual_review": True,
        "cases": results,
    }
    receipt_path = args.out_dir / "B04_source_intake_receipt.json"
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
