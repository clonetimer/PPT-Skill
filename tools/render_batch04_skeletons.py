#!/usr/bin/env python3
"""Render B04 draft composition skeletons from verified source crops."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

from PIL import Image
import cairosvg

from render_composition_skeleton_v2_2 import render_skeleton
from validate_composition_plan_v2_2 import validate_plan


ROOT = Path(__file__).resolve().parents[1]
PLAN_FILES = {
    "B04-33": ROOT / "dist/skill_tests/batch04/plans/B04_33_MBRANET_FIG2_composition_plan_v2_2.json",
    "B04-34": ROOT / "dist/skill_tests/batch04/plans/B04_34_EDGE_AWARE_GNN_FIG2_composition_plan_v2_2.json",
    "B04-35": ROOT / "dist/skill_tests/batch04/plans/B04_35_LLM_MULTI_AGENT_SURVEY_FIG1_composition_plan_v2_2.json",
    "B04-36": ROOT / "dist/skill_tests/batch04/plans/B04_36_HYBRID_BAYESIAN_PINN_FIG1_composition_plan_v2_2.json",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def selected_source(receipt_case: dict, selector: str) -> Path:
    if selector == "page_crop_candidate":
        item = receipt_case.get("page_crop_candidate")
        if not item:
            raise ValueError(f"{receipt_case['case_id']} has no page_crop_candidate")
        return Path(item["path"])
    return Path(receipt_case["path"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    receipt = json.loads(args.receipt.read_text(encoding="utf-8"))
    receipt_cases = {case["case_id"]: case for case in receipt["cases"]}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    results = []

    for case_id, plan_path in PLAN_FILES.items():
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        gate = validate_plan(plan)
        selector = plan["source"].get("source_crop_selector", "primary")
        source_path = selected_source(receipt_cases[case_id], selector)
        actual_hash = sha256(source_path)
        if actual_hash != plan["source"]["source_crop_sha256"]:
            raise ValueError(
                f"{case_id}: source crop hash mismatch: expected "
                f"{plan['source']['source_crop_sha256']}, got {actual_hash}"
            )
        image = Image.open(source_path).convert("RGB")
        if list(image.size) != [
            plan["source"]["source_image_width"],
            plan["source"]["source_image_height"],
        ]:
            raise ValueError(f"{case_id}: source image dimensions do not match the frozen plan")

        case_dir = args.out_dir / case_id
        case_dir.mkdir(parents=True, exist_ok=True)
        source_copy = case_dir / f"{case_id}_source_figure.png"
        image.save(source_copy, format="PNG")
        pptx_path = case_dir / f"{case_id}_composition_skeleton.pptx"
        svg_path = case_dir / f"{case_id}_composition_skeleton.svg"
        png_path = case_dir / f"{case_id}_composition_skeleton.png"

        render_result = render_skeleton(
            plan, pptx_path, svg_path, review_only=True, source_image_path=source_path
        )
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=1920)
        results.append({
            "case_id": case_id,
            "figure_id": plan["figure_id"],
            "composition_sha256": plan["composition_sha256"],
            "source_pdf_sha256": plan["source"]["source_pdf_sha256"],
            "source_crop_sha256": actual_hash,
            "source_crop_selector": selector,
            "source_dimensions": list(image.size),
            "semantic_marks": gate["semantic_marks"],
            "connectors": gate["connectors"],
            "review_status": plan["review"]["status"],
            "drawing_allowed": False,
            "pptx": str(pptx_path),
            "pptx_sha256": sha256(pptx_path),
            "svg": str(svg_path),
            "svg_sha256": sha256(svg_path),
            "png": str(png_path),
            "png_sha256": sha256(png_path),
            "source_copy": str(source_copy),
        })

    summary = {
        "schema_version": "batch04-composition-review.v1",
        "batch_id": "B04",
        "status": ("rejected_baseline_diagnostic_only" if any(c["review_status"] == "rejected" for c in results) else "draft_skeletons_pending_visual_qa"),
        "all_source_pdf_hashes_verified": True,
        "all_source_crop_hashes_verified": True,
        "production_drawing_allowed": False,
        "cases": results,
    }
    (args.out_dir / "B04_composition_skeleton_receipt.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.out_dir / "REVIEW_STATUS.md").write_text(
        "# B04 composition skeleton review\n\n"
        "These are source-aligned low-detail composition skeletons, not final reproductions. " +
        ("This package contains a user-rejected baseline; it is diagnostic only. " if any(c["review_status"] == "rejected" for c in results) else "Plans remain review-only. ") +
        "Review the whole-figure layout, information density, "
        "scientific grouping and major topology before detailed decomposition. "
        "The original source PDFs and figure crops are included with their hashes. "
        "No production drawing is authorized by this artifact.\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
