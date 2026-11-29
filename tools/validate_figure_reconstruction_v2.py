#!/usr/bin/env python3
"""Validate recursive visual-unit, topology and source-to-PPTX mapping records."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "specs/figure_reconstruction_v2.schema.json"


class ReconstructionRecordError(ValueError):
    pass


def _check_bbox(bbox, label):
    if len(bbox) != 4:
        raise ReconstructionRecordError(f"{label} must contain x,y,w,h")
    x, y, w, h = bbox
    if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 or y + h > 1:
        raise ReconstructionRecordError(f"{label} is outside normalized canvas bounds")


def validate_record(record: dict, require_ready: bool = False) -> dict:
    try:
        import jsonschema
    except ImportError as exc:
        raise ReconstructionRecordError("jsonschema is required") from exc
    jsonschema.validate(record, json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))

    tree = record["visual_unit_tree"]
    units = tree["units"]
    unit_ids = [u["id"] for u in units]
    if len(unit_ids) != len(set(unit_ids)):
        raise ReconstructionRecordError("visual-unit IDs must be unique")
    unit_map = {u["id"]: u for u in units}
    root_id = tree["root_id"]
    if root_id not in unit_map or unit_map[root_id]["parent_id"] is not None:
        raise ReconstructionRecordError("visual-unit root must exist and have no parent")

    expected_children = {uid: [] for uid in unit_ids}
    for unit in units:
        _check_bbox(unit["source_bbox_norm"], f"visual unit {unit['id']} bbox")
        parent = unit["parent_id"]
        if parent is not None:
            if parent not in unit_map:
                raise ReconstructionRecordError(f"unknown parent {parent} for {unit['id']}")
            expected_children[parent].append(unit["id"])
        for child in unit["child_ids"]:
            if child not in unit_map:
                raise ReconstructionRecordError(f"unknown child {child} for {unit['id']}")
    for uid, unit in unit_map.items():
        if set(unit["child_ids"]) != set(expected_children[uid]):
            raise ReconstructionRecordError(f"child_ids do not match parent links for {uid}")

    visited = set()
    active = set()
    def walk(uid):
        if uid in active:
            raise ReconstructionRecordError(f"cycle detected at visual unit {uid}")
        if uid in visited:
            return
        active.add(uid)
        for child in unit_map[uid]["child_ids"]:
            walk(child)
        active.remove(uid)
        visited.add(uid)
    walk(root_id)
    # Also inspect disconnected components so a cycle cannot hide behind the root.
    for uid in unit_ids:
        if uid not in visited:
            walk(uid)
    if visited != set(unit_ids):
        raise ReconstructionRecordError("visual-unit tree contains unreachable units")

    graph = record["topology_graph"]
    nodes = graph["nodes"]
    node_ids = [n["id"] for n in nodes]
    if len(node_ids) != len(set(node_ids)):
        raise ReconstructionRecordError("topology node IDs must be unique")
    node_map = {n["id"]: n for n in nodes}
    for node in nodes:
        if node["visual_unit_id"] not in unit_map:
            raise ReconstructionRecordError(f"node {node['id']} references an unknown visual unit")
        port_ids = [p["id"] for p in node["ports"]]
        if len(port_ids) != len(set(port_ids)):
            raise ReconstructionRecordError(f"port IDs must be unique on node {node['id']}")

    source_edge_ids = [e["id"] for e in graph["source_edges"]]
    if len(source_edge_ids) != len(set(source_edge_ids)):
        raise ReconstructionRecordError("source topology edge IDs must be unique")
    reconstructed_ids = [e["id"] for e in graph["reconstructed_edges"]]
    if len(reconstructed_ids) != len(set(reconstructed_ids)):
        raise ReconstructionRecordError("reconstructed edge IDs must be unique")

    def check_edges(edges, label):
        for edge in edges:
            source, target = edge["source_node_id"], edge["target_node_id"]
            if source not in node_map or target not in node_map:
                raise ReconstructionRecordError(f"{label} edge {edge['id']} references an unknown node")
            for endpoint, port_key in [(source, "source_port_id"), (target, "target_port_id")]:
                port_id = edge.get(port_key)
                if port_id and port_id not in {p["id"] for p in node_map[endpoint]["ports"]}:
                    raise ReconstructionRecordError(f"{label} edge {edge['id']} references unknown port {port_id}")
    check_edges(graph["source_edges"], "source")
    check_edges(graph["reconstructed_edges"], "reconstructed")

    source_edge_map = {e["id"]: e for e in graph["source_edges"]}
    if not set(graph["critical_edge_ids"]).issubset(source_edge_map):
        raise ReconstructionRecordError("critical_edge_ids must refer to source_edges")
    reconstructed_signatures = {
        (e["source_node_id"], e["target_node_id"], e["relation"], e["direction"])
        for e in graph["reconstructed_edges"]
    }
    critical = [source_edge_map[eid] for eid in graph["critical_edge_ids"]]
    recovered = sum(
        (e["source_node_id"], e["target_node_id"], e["relation"], e["direction"]) in reconstructed_signatures
        for e in critical
    )
    critical_recall = recovered / len(critical) if critical else 1.0

    mappings = record["element_mappings"]
    mapping_units = [m["source_unit_id"] for m in mappings]
    if len(mapping_units) != len(set(mapping_units)):
        raise ReconstructionRecordError("each source visual unit may have only one mapping record")
    mapped_unit_ids = set(mapping_units)
    for mapping in mappings:
        if mapping["source_unit_id"] not in unit_map:
            raise ReconstructionRecordError(f"mapping references unknown source unit {mapping['source_unit_id']}")
        _check_bbox(mapping["source_bbox_norm"], f"mapping {mapping['source_unit_id']} source bbox")
        if mapping.get("target_bbox_norm"):
            _check_bbox(mapping["target_bbox_norm"], f"mapping {mapping['source_unit_id']} target bbox")
        if mapping["implementation"] in {"source_image", "raster_asset"}:
            if mapping["editability"] != "raster_asset" or not mapping.get("source_asset_id"):
                raise ReconstructionRecordError("source image mappings must declare raster_asset and source_asset_id")
        if mapping["implementation"] in {"native_shape", "native_text", "native_connector"} and mapping["editability"] == "raster_asset":
            raise ReconstructionRecordError("native implementations cannot be labelled as raster assets")

    leaf_units = {u["id"] for u in units if not u["child_ids"] and u["id"] != root_id}
    unmapped_leaves = sorted(leaf_units - mapped_unit_ids)
    all_element_ids = [eid for m in mappings for eid in m["figure_spec_element_ids"]]
    duplicate_element_ids = sorted({eid for eid in all_element_ids if all_element_ids.count(eid) > 1})

    assets = {a["id"]: a for a in record["assets"]}
    if len(assets) != len(record["assets"]):
        raise ReconstructionRecordError("asset IDs must be unique")
    for mapping in mappings:
        asset_id = mapping.get("source_asset_id")
        if asset_id and asset_id not in assets:
            raise ReconstructionRecordError(f"mapping references unknown asset {asset_id}")

    comparison = record["render_comparison"]
    for region in comparison["regions"]:
        _check_bbox(region["source_bbox_norm"], f"render region {region['id']} source bbox")
        _check_bbox(region["target_bbox_norm"], f"render region {region['id']} target bbox")

    if require_ready:
        if unmapped_leaves:
            raise ReconstructionRecordError(f"unmapped leaf visual units: {unmapped_leaves}")
        if duplicate_element_ids:
            raise ReconstructionRecordError(f"duplicate FigureSpec element IDs: {duplicate_element_ids}")
        if critical_recall < 1.0:
            raise ReconstructionRecordError(f"critical topology edge recall is {critical_recall:.3f}; expected 1.0")
        if any(m["review_status"] != "passed" for m in mappings):
            raise ReconstructionRecordError("all element mappings must pass review")
        if any(r["status"] != "reviewed" for r in comparison["regions"]):
            raise ReconstructionRecordError("all render regions must be reviewed")
        if comparison["overall_status"] != "reviewed":
            raise ReconstructionRecordError("render comparison must be reviewed")
        if any(record["review"][key] != "passed" for key in ["scientific_semantics","topology","source_visual_fidelity","editability","final_size_render"]):
            raise ReconstructionRecordError("all technical review gates must pass")
        if record["review"]["independent_review"] != "passed" or record["review"]["user_approval"] != "approved":
            raise ReconstructionRecordError("independent review and user approval are required")

    ready = (
        not unmapped_leaves and not duplicate_element_ids and critical_recall == 1.0
        and all(m["review_status"] == "passed" for m in mappings)
        and all(r["status"] == "reviewed" for r in comparison["regions"])
        and comparison["overall_status"] == "reviewed"
        and all(record["review"][key] == "passed" for key in ["scientific_semantics","topology","source_visual_fidelity","editability","final_size_render"])
        and record["review"]["independent_review"] == "passed"
        and record["review"]["user_approval"] == "approved"
    )
    return {
        "figure_id": record["figure_id"],
        "visual_units": len(units),
        "topology_nodes": len(nodes),
        "source_edges": len(graph["source_edges"]),
        "reconstructed_edges": len(graph["reconstructed_edges"]),
        "critical_edge_recall": critical_recall,
        "element_mappings": len(mappings),
        "unmapped_leaf_units": unmapped_leaves,
        "duplicate_figure_spec_element_ids": duplicate_element_ids,
        "render_regions": len(comparison["regions"]),
        "ready_for_release": ready,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    parser.add_argument("--require-ready", action="store_true")
    args = parser.parse_args()
    result = validate_record(json.loads(args.record.read_text(encoding="utf-8")), args.require_ready)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(f"RECONSTRUCTION RECORD BLOCKED: {exc}")
