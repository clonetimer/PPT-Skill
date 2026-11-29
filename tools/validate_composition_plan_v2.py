#!/usr/bin/env python3
"""Fail-closed validator for composition-first scientific figure plans."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "specs/composition_plan_v2.schema.json"


class CompositionPlanError(ValueError):
    pass


def canonical_digest(value: dict) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def validate_plan(plan: dict, require_approved: bool = False) -> dict:
    try:
        import jsonschema
    except ImportError as exc:
        raise CompositionPlanError("jsonschema is required for composition-plan validation") from exc

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(plan, schema)
    composition = plan["composition"]
    panels = composition["panels"]
    panel_ids = [panel["id"] for panel in panels]
    if len(panel_ids) != len(set(panel_ids)):
        raise CompositionPlanError("panel IDs must be unique")
    if set(composition["reading_order"]) != set(panel_ids):
        raise CompositionPlanError("reading_order must include every panel exactly once")
    if len(composition["reading_order"]) != len(panel_ids):
        raise CompositionPlanError("reading_order contains duplicate panel IDs")

    for panel in panels:
        x, y, w, h = panel["bbox_norm"]
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 or y + h > 1:
            raise CompositionPlanError(f"panel {panel['id']} has an out-of-canvas bounding box")

    hierarchy = composition["visual_hierarchy"]
    tiers = [hierarchy["primary"], hierarchy["secondary"], hierarchy["tertiary"]]
    flattened = [item for tier in tiers for item in tier]
    if len(flattened) != len(set(flattened)) or set(flattened) != set(panel_ids):
        raise CompositionPlanError("visual_hierarchy must assign every panel to exactly one tier")
    expected_priority = {item: index for index, tier in enumerate(tiers, start=1) for item in tier}
    for panel in panels:
        if panel["priority"] != expected_priority[panel["id"]]:
            raise CompositionPlanError(f"panel {panel['id']} priority disagrees with visual_hierarchy")

    digest = canonical_digest(composition)
    if digest != plan["composition_sha256"]:
        raise CompositionPlanError("composition_sha256 is stale; freeze the exact composition before mapping elements")

    if plan["review"]["status"] == "approved":
        if not plan["source"]["source_verified"]:
            raise CompositionPlanError("an approved composition requires a verified source PDF and figure crop")
        if not plan["source"]["source_pdf_sha256"] or not plan["source"]["source_crop_sha256"]:
            raise CompositionPlanError("an approved composition requires source PDF and crop SHA-256 values")
        if any(p["source_bbox_status"] != "source_verified" for p in panels):
            raise CompositionPlanError("an approved composition requires source-verified panel bounds")
        if not plan["review"]["evidence"]:
            raise CompositionPlanError("an approved composition requires review evidence")

    if require_approved and plan["review"]["status"] != "approved":
        raise CompositionPlanError(f"composition gate is {plan['review']['status']}; drawing is blocked")

    return {
        "figure_id": plan["figure_id"],
        "status": plan["review"]["status"],
        "panels": len(panels),
        "reading_order": composition["reading_order"],
        "composition_sha256": digest,
        "source_verified": plan["source"]["source_verified"],
        "drawing_allowed": plan["review"]["status"] == "approved" and plan["source"]["source_verified"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("--require-approved", action="store_true")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    result = validate_plan(plan, require_approved=args.require_approved)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CompositionPlanError as exc:
        raise SystemExit(f"COMPOSITION GATE BLOCKED: {exc}")
