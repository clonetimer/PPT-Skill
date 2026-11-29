#!/usr/bin/env python3
"""Fail-closed validator for R2.1 composition plans and semantic skeleton geometry."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "specs/composition_plan_v2_1.schema.json"


class CompositionPlanError(ValueError):
    pass


def canonical_digest(value: dict) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _inside_point(point, bbox, tolerance=1e-6):
    x, y = point
    bx, by, bw, bh = bbox
    return bx - tolerance <= x <= bx + bw + tolerance and by - tolerance <= y <= by + bh + tolerance


def _bbox_inside(inner, outer, tolerance=1e-6):
    ix, iy, iw, ih = inner
    ox, oy, ow, oh = outer
    return ix >= ox - tolerance and iy >= oy - tolerance and ix + iw <= ox + ow + tolerance and iy + ih <= oy + oh + tolerance


def validate_plan(plan: dict, require_approved: bool = False) -> dict:
    try:
        import jsonschema
    except ImportError as exc:
        raise CompositionPlanError("jsonschema is required for R2.1 composition-plan validation") from exc

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(plan, schema)
    composition = plan["composition"]
    panels = composition["panels"]
    panel_ids = [p["id"] for p in panels]
    if len(panel_ids) != len(set(panel_ids)):
        raise CompositionPlanError("panel IDs must be unique")
    if set(composition["reading_order"]) != set(panel_ids) or len(composition["reading_order"]) != len(panel_ids):
        raise CompositionPlanError("reading_order must include every panel exactly once")
    panel_map = {p["id"]: p for p in panels}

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

    marks = composition["skeleton_marks"]
    mark_ids = [m["id"] for m in marks]
    if len(mark_ids) != len(set(mark_ids)):
        raise CompositionPlanError("skeleton mark IDs must be unique")
    mark_counts = {panel_id: 0 for panel_id in panel_ids}
    for mark in marks:
        if mark["panel_id"] not in panel_map:
            raise CompositionPlanError(f"mark {mark['id']} references an unknown panel")
        x, y, w, h = mark["bbox_norm"]
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 or y + h > 1:
            raise CompositionPlanError(f"mark {mark['id']} has an out-of-canvas bounding box")
        if not _bbox_inside(mark["bbox_norm"], panel_map[mark["panel_id"]]["bbox_norm"]):
            raise CompositionPlanError(f"mark {mark['id']} lies outside its declared panel")
        mark_counts[mark["panel_id"]] += 1
    missing_marks = [pid for pid, count in mark_counts.items() if count == 0]
    if missing_marks:
        raise CompositionPlanError(f"every panel requires at least one semantic skeleton mark: {missing_marks}")

    connectors = composition["connectors"]
    connector_ids = [c["id"] for c in connectors]
    if len(connector_ids) != len(set(connector_ids)):
        raise CompositionPlanError("connector IDs must be unique")
    for connector in connectors:
        if connector["from_panel"] not in panel_map or connector["to_panel"] not in panel_map:
            raise CompositionPlanError(f"connector {connector['id']} references an unknown panel")
        points = connector["points_norm"]
        if len(points) < 2:
            raise CompositionPlanError(f"connector {connector['id']} requires at least two route points")
        for point in points:
            if len(point) != 2 or not (0 <= point[0] <= 1 and 0 <= point[1] <= 1):
                raise CompositionPlanError(f"connector {connector['id']} has a point outside the canvas")
        if not _inside_point(points[0], panel_map[connector["from_panel"]]["bbox_norm"]):
            raise CompositionPlanError(f"connector {connector['id']} does not start inside its source panel")
        if not _inside_point(points[-1], panel_map[connector["to_panel"]]["bbox_norm"]):
            raise CompositionPlanError(f"connector {connector['id']} does not end inside its target panel")

    digest = canonical_digest(composition)
    if digest != plan["composition_sha256"]:
        raise CompositionPlanError("composition_sha256 is stale; freeze the exact composition before mapping elements")

    source = plan["source"]
    if plan["review"]["status"] == "approved":
        if not source["source_verified"] or not source["source_pdf_sha256"] or not source["source_crop_sha256"]:
            raise CompositionPlanError("approved composition requires verified source PDF and crop SHA-256 values")
        if any(p["source_bbox_status"] != "source_verified" for p in panels):
            raise CompositionPlanError("approved composition requires source-verified panel bounds")
        if not plan["review"]["evidence"]:
            raise CompositionPlanError("approved composition requires review evidence")

    if require_approved and plan["review"]["status"] != "approved":
        raise CompositionPlanError(f"composition gate is {plan['review']['status']}; production drawing is blocked")

    return {
        "figure_id": plan["figure_id"],
        "status": plan["review"]["status"],
        "panels": len(panels),
        "semantic_marks": len(marks),
        "connectors": len(connectors),
        "composition_sha256": digest,
        "source_verified": source["source_verified"],
        "drawing_allowed": plan["review"]["status"] == "approved" and source["source_verified"],
        "review_only": plan["review"]["status"] != "approved",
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
        raise SystemExit(f"R2.1 COMPOSITION GATE BLOCKED: {exc}")
