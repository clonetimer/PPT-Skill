#!/usr/bin/env python3
"""Fail-closed validation for source-aligned R2.2 composition plans."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "specs/composition_plan_v2_2.schema.json"


class CompositionPlanError(ValueError):
    pass


def canonical_digest(value: dict) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def inside(point, bbox, tolerance=1e-6):
    x, y = point
    bx, by, bw, bh = bbox
    return bx - tolerance <= x <= bx + bw + tolerance and by - tolerance <= y <= by + bh + tolerance


def bbox_inside(inner, outer, tolerance=1e-6):
    ix, iy, iw, ih = inner
    ox, oy, ow, oh = outer
    return ix >= ox - tolerance and iy >= oy - tolerance and ix + iw <= ox + ow + tolerance and iy + ih <= oy + oh + tolerance


def validate_plan(plan: dict, require_approved: bool = False) -> dict:
    try:
        import jsonschema
    except ImportError as exc:
        raise CompositionPlanError("jsonschema is required for R2.2 plan validation") from exc

    jsonschema.validate(plan, json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))
    comp = plan["composition"]
    panels = comp["panels"]
    panel_ids = [p["id"] for p in panels]
    if len(panel_ids) != len(set(panel_ids)):
        raise CompositionPlanError("panel IDs must be unique")
    if set(comp["reading_order"]) != set(panel_ids) or len(comp["reading_order"]) != len(panel_ids):
        raise CompositionPlanError("reading_order must include every panel exactly once")
    panel_map = {p["id"]: p for p in panels}

    for panel in panels:
        x, y, w, h = panel["bbox_norm"]
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 or y + h > 1:
            raise CompositionPlanError(f"panel {panel['id']} is outside the canvas")

    hierarchy = comp["visual_hierarchy"]
    tiers = [hierarchy["primary"], hierarchy["secondary"], hierarchy["tertiary"]]
    assigned = [item for tier in tiers for item in tier]
    if len(assigned) != len(set(assigned)) or set(assigned) != set(panel_ids):
        raise CompositionPlanError("visual hierarchy must assign every panel exactly once")
    expected_priority = {item: level for level, tier in enumerate(tiers, 1) for item in tier}
    for panel in panels:
        if panel["priority"] != expected_priority[panel["id"]]:
            raise CompositionPlanError(f"priority mismatch for {panel['id']}")

    mark_ids = [m["id"] for m in comp["skeleton_marks"]]
    if len(mark_ids) != len(set(mark_ids)):
        raise CompositionPlanError("skeleton mark IDs must be unique")
    counts = {pid: 0 for pid in panel_ids}
    for mark in comp["skeleton_marks"]:
        if mark["panel_id"] not in panel_map:
            raise CompositionPlanError(f"unknown panel for mark {mark['id']}")
        x, y, w, h = mark["bbox_norm"]
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 or y + h > 1:
            raise CompositionPlanError(f"mark {mark['id']} is outside the canvas")
        if not bbox_inside(mark["bbox_norm"], panel_map[mark["panel_id"]]["bbox_norm"]):
            raise CompositionPlanError(f"mark {mark['id']} is outside its panel")
        if mark["kind"] == "source_crop":
            sx, sy, sw, sh = mark.get("source_bbox_px", [0, 0, 0, 0])
            source = plan["source"]
            if sx < 0 or sy < 0 or sw <= 0 or sh <= 0 or sx + sw > source.get("source_image_width", 0) or sy + sh > source.get("source_image_height", 0):
                raise CompositionPlanError(f"source crop {mark['id']} is outside the frozen source image")
        counts[mark["panel_id"]] += 1
    empty = [pid for pid, count in counts.items() if count == 0]
    if empty:
        raise CompositionPlanError(f"every panel needs source-specific marks: {empty}")

    connector_ids = [c["id"] for c in comp["connectors"]]
    if len(connector_ids) != len(set(connector_ids)):
        raise CompositionPlanError("connector IDs must be unique")
    for connector in comp["connectors"]:
        source = connector["from_panel"]
        target = connector["to_panel"]
        if source not in panel_map or target not in panel_map:
            raise CompositionPlanError(f"unknown panel in connector {connector['id']}")
        points = connector["points_norm"]
        if len(points) < 2:
            raise CompositionPlanError(f"connector {connector['id']} needs at least two points")
        for point in points:
            if len(point) != 2 or not (0 <= point[0] <= 1 and 0 <= point[1] <= 1):
                raise CompositionPlanError(f"connector {connector['id']} leaves the canvas")
        if not inside(points[0], panel_map[source]["bbox_norm"]):
            raise CompositionPlanError(f"connector {connector['id']} does not start in {source}")
        if not inside(points[-1], panel_map[target]["bbox_norm"]):
            raise CompositionPlanError(f"connector {connector['id']} does not end in {target}")

    digest = canonical_digest(comp)
    if digest != plan["composition_sha256"]:
        raise CompositionPlanError("composition_sha256 mismatch; update the frozen plan hash")

    src = plan["source"]
    if plan["review"]["status"] == "approved":
        if not src["source_verified"] or not src["source_pdf_sha256"] or not src["source_crop_sha256"]:
            raise CompositionPlanError("approved plan requires verified PDF and crop hashes")
        if any(p["source_bbox_status"] != "source_verified" for p in panels):
            raise CompositionPlanError("approved plan requires source-verified panel bounds")
        if not plan["review"]["evidence"]:
            raise CompositionPlanError("approved plan requires review evidence")

    if require_approved and plan["review"]["status"] != "approved":
        raise CompositionPlanError(f"composition status is {plan['review']['status']}; production drawing is blocked")

    return {
        "figure_id": plan["figure_id"],
        "status": plan["review"]["status"],
        "panels": len(panels),
        "semantic_marks": len(comp["skeleton_marks"]),
        "connectors": len(comp["connectors"]),
        "composition_sha256": digest,
        "drawing_allowed": plan["review"]["status"] == "approved" and src["source_verified"],
        "review_only": plan["review"]["status"] != "approved",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("--require-approved", action="store_true")
    args = parser.parse_args()
    result = validate_plan(json.loads(args.plan.read_text(encoding="utf-8")), args.require_approved)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        raise SystemExit(f"R2.2 COMPOSITION GATE BLOCKED: {exc}")
