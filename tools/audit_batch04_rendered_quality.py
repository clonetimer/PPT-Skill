#!/usr/bin/env python3
"""Source-relative rendered quality diagnostics for the B04 review-only packet."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "dist/skill_tests/batch04/B04_user_rejection_20261129.json"
# Provisional B04 presentation review profile at the native 13.333-inch width.
# These are engineering screening floors, not a universal journal specification.
MIN_RUN_PT = 10.0
TARGET_RUN_PT = 12.0


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def edge_stats(image, width=1200, threshold=25, tile=40):
    """Fixed-width luminance-gradient diagnostics, excluding incomplete tiles."""
    image = image.convert("L")
    h = max(1, round(width * image.height / image.width))
    image = image.resize((width, h), Image.Resampling.BICUBIC)
    dx = Image.new("L", image.size)
    dy = Image.new("L", image.size)
    if width > 1:
        dx.paste(ImageChops.difference(image.crop((0, 0, width-1, h)), image.crop((1, 0, width, h))), (0, 0))
    if h > 1:
        dy.paste(ImageChops.difference(image.crop((0, 0, width, h-1)), image.crop((0, 1, width, h))), (0, 0))
    mask = ImageChops.lighter(dx, dy).point([0 if i <= threshold else 255 for i in range(256)])
    tiles = [
        mask.crop((x, y, x+tile, y+tile)).histogram()[255] / (tile*tile)
        for y in range(0, h-tile+1, tile) for x in range(0, width-tile+1, tile)
    ]
    return {
        "width": width, "height": h,
        "edge_percent": round(100*mask.histogram()[255]/(width*h), 4),
        "sparse_tile_percent": round(100*sum(v < .005 for v in tiles)/len(tiles), 4) if tiles else None,
    }


def pptx_typography(path):
    """Inspect explicit font sizes of actual native text runs, not just plan labels."""
    prs = Presentation(path)
    sizes, violations, unknown = [], [], []
    def visit(shapes, slide_number):
        for shape in shapes:
            if hasattr(shape, "shapes"):
                visit(shape.shapes, slide_number)
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    if not run.text.strip():
                        continue
                    size = run.font.size or paragraph.font.size
                    entry = {"slide": slide_number, "shape_id": shape.shape_id, "text": run.text}
                    if size is None:
                        unknown.append(entry)
                        continue
                    pt = size.pt
                    sizes.append(pt)
                    if pt < MIN_RUN_PT:
                        violations.append({**entry, "pt": pt})
    for n, slide in enumerate(prs.slides, 1):
        visit(slide.shapes, n)
    return {
        "slide_width_inches": round(prs.slide_width / 914400, 4),
        "slide_height_inches": round(prs.slide_height / 914400, 4),
        "explicit_text_runs": len(sizes),
        "min_pt": min(sizes) if sizes else None,
        "under_10pt": sum(x < MIN_RUN_PT for x in sizes),
        "under_12pt": sum(x < TARGET_RUN_PT for x in sizes),
        "below_floor_runs": violations,
        "unknown_font_runs": unknown,
        "raster_text_requires_manual_review": True,
    }


def audit_case(review_dir, case, rejected):
    cid = case["case_id"]
    folder = review_dir / cid
    src = folder / f"{cid}_source_figure.png"
    png = folder / f"{cid}_composition_skeleton.png"
    pptx = folder / f"{cid}_composition_skeleton.pptx"
    if sha256(png) != case["png_sha256"] or sha256(pptx) != case["pptx_sha256"]:
        raise ValueError(f"{cid}: artifact hash mismatch")
    with Image.open(src) as source, Image.open(png) as candidate:
        s, c = edge_stats(source), edge_stats(candidate)
    typography = pptx_typography(pptx)
    warnings, blockers = [], []
    if c["edge_percent"] < .85 * s["edge_percent"]:
        warnings.append("SOURCE_RELATIVE_EDGE_DENSITY_DROP: inspect missing detail and internal gaps")
    if s["sparse_tile_percent"] is not None and c["sparse_tile_percent"] is not None:
        if c["sparse_tile_percent"] > s["sparse_tile_percent"] + 5:
            warnings.append("INTERNAL_SPARSE_TILE_INCREASE: inspect source-aligned regions")
    if typography["under_10pt"] or typography["unknown_font_runs"] or not typography["explicit_text_runs"]:
        blockers.append("NATIVE_TEXT_FLOOR_OR_UNVERIFIED_SIZE")
    if typography["under_12pt"]:
        warnings.append("REVIEW_TEXT_BELOW_12PT_TARGET: verify final-size readability")
    if rejected.get("composition_sha256") == case["composition_sha256"]:
        blockers.append("USER_REJECTED_FROZEN_COMPOSITION")
    if case["review_status"] != "approved":
        blockers.append("NO_CURRENT_USER_COMPOSITION_APPROVAL")
    return {
        "case_id": cid, "composition_sha256": case["composition_sha256"],
        "png_sha256": case["png_sha256"], "pptx_sha256": case["pptx_sha256"],
        "source_edges": s, "candidate_edges": c, "native_typography": typography,
        "warnings": warnings, "blockers": blockers,
        "status": "blocked" if blockers else "manual_review_required",
        "production_drawing_allowed": False,
    }


def audit_packet(review_dir):
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    rejected = {x["case_id"]: x for x in ledger["cases"]}
    receipt = json.loads((review_dir / "B04_composition_skeleton_receipt.json").read_text(encoding="utf-8"))
    cases = [audit_case(review_dir, c, rejected.get(c["case_id"], {})) for c in receipt["cases"]]
    if len(cases) != 4 or {c["case_id"] for c in cases} != set(rejected):
        raise ValueError("expected exactly four distinct B04 cases")
    return {
        "schema_version": "batch04.rendered-visual-quality.v1",
        "profile": {"min_native_run_pt": MIN_RUN_PT, "target_native_run_pt": TARGET_RUN_PT, "reference_width_inches": 13.333},
        "evidence_limit": "SVG-rendered PNG is not an Office-host PPTX render; edge metrics are diagnostic, not an aesthetic or scientific score. Native text sizes do not cover text embedded in source crops. Final-size inspection and user approval remain mandatory.",
        "production_drawing_allowed": False,
        "next_batch_allowed": False,
        "cases": cases,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--review-dir", type=Path, required=True)
    parser.add_argument("--require-ready", action="store_true", help="fail if any current review blocker remains")
    args = parser.parse_args()
    report = audit_packet(args.review_dir)
    (args.review_dir / "B04_rendered_visual_quality.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.require_ready and any(c["blockers"] for c in report["cases"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
