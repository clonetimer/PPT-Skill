"""R2 high-fidelity figure reproduction contracts and source/render critic.

This module validates reviewed source structure and reports comparison evidence.
It does not infer scientific semantics or auto-approve visual quality.
"""
from __future__ import annotations

import hashlib
import json
import math
import unicodedata
from pathlib import Path

import fitz
from PIL import Image, ImageChops, ImageDraw
from pptx import Presentation

from reference_figure_analysis import analyze_reference_pdf, find_figure_bbox_from_anchors


class ReproductionError(ValueError):
    """The source-to-output reproduction contract is incomplete or inconsistent."""


ROUTES = {"native_vector", "native_text", "route_geometry", "raster_asset", "complex_asset", "hybrid"}
EDITABILITY = {"native", "replaceable", "raster_only", "hybrid"}
RISKS = {"low", "medium", "high"}
DIRECTIONS = {"forward", "reverse", "bidirectional", "undirected"}


def _need(condition, message):
    if not condition:
        raise ReproductionError(message)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _norm(value):
    return "".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def _bbox(value, owner):
    _need(isinstance(value, list) and len(value) == 4, f"{owner}: source bbox must be [x0,y0,x1,y1]")
    _need(all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
              for v in value), f"{owner}: bbox values must be finite numbers")
    x0, y0, x1, y1 = value
    _need(0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1,
          f"{owner}: bbox must be positive and normalized to the source crop")


def _keyed(items, owner):
    _need(isinstance(items, list), f"{owner}: expected list")
    out = {}
    for item in items:
        _need(isinstance(item, dict) and _text(item.get("id")), f"{owner}: every item needs an id")
        _need(item["id"] not in out, f"{owner}: duplicate id {item['id']}")
        out[item["id"]] = item
    return out


def _validate_unit_tree(units):
    by_id = _keyed(units, "visual_units")
    roots = [u for u in by_id.values() if u.get("parent_id") is None]
    _need(len(roots) == 1, "visual_units: exactly one root unit is required")
    for uid, unit in by_id.items():
        parent = unit.get("parent_id")
        _need(parent is None or parent in by_id, f"visual_units: unknown parent for {uid}")
        _need(_text(unit.get("kind")) and _text(unit.get("semantic_role")),
              f"visual_units: kind and semantic_role required for {uid}")
        _bbox(unit.get("source_bbox"), uid)
        _need(unit.get("route") in ROUTES, f"visual_units: unsupported implementation route for {uid}")
        _need(unit.get("editability") in EDITABILITY, f"visual_units: invalid editability for {uid}")
        _need(unit.get("risk") in RISKS, f"visual_units: invalid risk for {uid}")
        _need(type(unit.get("critical")) is bool, f"visual_units: critical must be boolean for {uid}")
        _need(type(unit.get("reading_order")) is int and unit["reading_order"] >= 0,
              f"visual_units: reading_order must be a nonnegative integer for {uid}")
    visiting, visited = set(), set()

    def visit(uid):
        if uid in visiting:
            raise ReproductionError("visual_units: parent cycle detected")
        if uid in visited:
            return
        visiting.add(uid)
        parent = by_id[uid].get("parent_id")
        if parent is not None:
            visit(parent)
        visiting.remove(uid)
        visited.add(uid)

    for uid in by_id:
        visit(uid)
    return by_id


def validate_reproduction_contract(contract, mapping, figure_spec, source_root="."):
    """Validate source/style/unit/topology/mapping completeness before rendering QA."""
    _need(isinstance(contract, dict), "contract must be an object")
    _need(contract.get("schema_version") == "r2-figure-reproduction-1.0", "unsupported R2 schema_version")
    _need(_text(contract.get("id")) and _text(contract.get("claim")), "contract id and claim are required")
    root = Path(source_root).resolve()
    ref = contract.get("reference")
    _need(isinstance(ref, dict), "reference source record is required")
    source_path = Path(ref.get("path", ""))
    source_path = source_path if source_path.is_absolute() else root / source_path
    _need(source_path.is_file(), "reference PDF is missing")
    _need(_text(ref.get("sha256")) and _sha(source_path) == ref["sha256"],
          "reference PDF hash mismatch or stale source")
    _need(type(ref.get("page_index")) is int and ref["page_index"] >= 0,
          "reference page_index must be zero-based")
    crop = ref.get("crop_rect")
    _need(isinstance(crop, list) and len(crop) == 4 and
          all(isinstance(v, (int, float)) and math.isfinite(v) for v in crop) and
          crop[0] < crop[2] and crop[1] < crop[3], "reference crop_rect is invalid")
    analysis_path = Path(ref.get("analysis_path", ""))
    analysis_path = analysis_path if analysis_path.is_absolute() else root / analysis_path
    _need(analysis_path.is_file(), "reference analysis file is missing")
    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    _need(analysis.get("source_sha256") == ref["sha256"],
          "reference analysis is stale for current source hash")
    _need(analysis.get("page_index") == ref["page_index"], "reference analysis page mismatch")
    _need(analysis.get("crop_rect_pt") == [round(float(v), 3) for v in crop],
          "reference analysis crop mismatch")

    style = contract.get("source_style")
    _need(isinstance(style, dict), "source_style with 5–7 inspected anchors is required")
    anchors = style.get("anchors")
    _need(isinstance(anchors, list) and 5 <= len(anchors) <= 7,
          "source_style requires 5–7 distinct inspected anchors")
    anchor_ids = set()
    for anchor in anchors:
        _need(isinstance(anchor, dict) and _text(anchor.get("id")) and anchor["id"] not in anchor_ids,
              "source_style anchor IDs must be present and unique")
        anchor_ids.add(anchor["id"])
        for key in ("category", "observation", "evidence_locator", "transfer"):
            _need(_text(anchor.get(key)), f"source_style anchor {anchor['id']} missing {key}")

    units = _validate_unit_tree(contract.get("visual_units"))
    marks = _keyed(contract.get("source_marks"), "source_marks")
    _need(marks, "source_marks cannot be empty")
    for mid, mark in marks.items():
        _need(mark.get("unit_id") in units, f"source mark {mid} references unknown visual unit")
        _bbox(mark.get("source_bbox"), mid)
        _need(_text(mark.get("meaning")) and _text(mark.get("evidence_locator")),
              f"source mark {mid} needs meaning and evidence locator")
        _need(isinstance(mark.get("labels"), list) and all(_text(x) for x in mark["labels"]),
              f"source mark {mid} labels must be a list of nonempty strings")
        _need(type(mark.get("critical")) is bool, f"source mark {mid} critical must be boolean")

    relations = _keyed(contract.get("expected_relations"), "expected_relations")
    _need(relations, "expected_relations cannot be empty")
    for rid, edge in relations.items():
        _need(edge.get("source") in marks and edge.get("target") in marks,
              f"expected relation {rid} has unknown source/target mark")
        _need(edge.get("direction") in DIRECTIONS and _text(edge.get("role")) and
              _text(edge.get("evidence_locator")), f"expected relation {rid} is incomplete")
        _need(type(edge.get("critical")) is bool, f"expected relation {rid} critical must be boolean")

    _need(isinstance(figure_spec, dict) and isinstance(figure_spec.get("elements"), list),
          "figure_spec must contain an elements list")
    element_ids = [e.get("id") for e in figure_spec["elements"] if isinstance(e, dict)]
    _need(all(_text(x) for x in element_ids) and len(element_ids) == len(set(element_ids)),
          "figure_spec element IDs must be nonempty and unique")
    element_set = set(element_ids)
    _need(isinstance(mapping, dict), "mapping must be an object")

    unit_map = mapping.get("visual_units", {})
    _need(set(unit_map) == set(units), "visual unit mapping must cover every source visual unit exactly")
    for uid, item in unit_map.items():
        ids = item.get("element_ids") if isinstance(item, dict) else None
        _need(isinstance(ids, list) and ids and len(ids) == len(set(ids)),
              f"visual unit mapping missing/duplicate elements for {uid}")
        _need(set(ids) <= element_set, f"visual unit mapping references unknown FigureSpec element for {uid}")
        _need(_text(item.get("implementation")), f"visual unit mapping needs implementation for {uid}")

    mark_map = mapping.get("source_marks", {})
    _need(set(mark_map) == set(marks), "source mark mapping must cover every source mark exactly")
    for mid, item in mark_map.items():
        ids = item.get("element_ids") if isinstance(item, dict) else None
        _need(isinstance(ids, list) and ids and len(ids) == len(set(ids)),
              f"source mark mapping missing/duplicate elements for {mid}")
        _need(set(ids) <= element_set, f"source mark mapping references unknown FigureSpec element for {mid}")

    relation_map = mapping.get("relations", {})
    _need(set(relation_map) == set(relations), "relation mapping must cover every expected relation exactly")
    for rid, expected in relations.items():
        actual = relation_map[rid]
        _need(isinstance(actual.get("element_ids"), list) and actual["element_ids"],
              f"relation mapping missing output elements for {rid}")
        _need(set(actual["element_ids"]) <= element_set,
              f"relation mapping references unknown FigureSpec element for {rid}")
        for key in ("source", "target", "direction", "role"):
            _need(actual.get(key) == expected.get(key), f"relation {rid} mapping {key} mismatch")

    return {
        "passed": True,
        "source_sha256": ref["sha256"],
        "style_anchor_count": len(anchors),
        "visual_unit_count": len(units),
        "source_mark_count": len(marks),
        "critical_relation_count": sum(bool(x["critical"]) for x in relations.values()),
        "figure_element_count": len(element_ids),
    }


def _pdf_text(pdf_path):
    doc = fitz.open(pdf_path)
    try:
        return "\n".join(page.get_text() for page in doc)
    finally:
        doc.close()


def _render_pdf_page(pdf_path, dpi=120):
    doc = fitz.open(pdf_path)
    try:
        if not len(doc):
            raise ReproductionError("candidate PDF has no pages")
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(dpi / 72, dpi / 72), alpha=False)
        return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    finally:
        doc.close()


def _fit(image, max_w, max_h):
    image = image.convert("RGB")
    scale = min(max_w / image.width, max_h / image.height)
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    return image.resize(size, Image.Resampling.LANCZOS)


def extract_pptx_element_map(pptx_path):
    """Return stable semantic shape names and PowerPoint shape IDs."""
    deck = Presentation(pptx_path)
    result = {}
    for slide_index, slide in enumerate(deck.slides):
        for shape in slide.shapes:
            name = str(getattr(shape, "name", "") or "")
            if name:
                result[name] = {"shape_id": int(shape.shape_id), "slide_index": slide_index,
                                "shape_type": str(shape.shape_type)}
    return result


def validate_rendered_mapping(pptx_path, mapping):
    """Check that every FigureSpec element referenced by the contract survived in PPTX."""
    actual = extract_pptx_element_map(pptx_path)
    required = set()
    for section in ("visual_units", "source_marks", "relations"):
        for item in mapping.get(section, {}).values():
            required.update(item.get("element_ids", []))
    missing = [element_id for element_id in sorted(required)
               if element_id not in actual and not any(name.startswith(element_id + "__") for name in actual)]
    _need(not missing, "PPTX is missing stable FigureSpec element identities: " + ", ".join(missing))
    return {"passed": True, "mapped_element_count": len(required),
            "actual_named_shape_count": len(actual), "shape_map": actual}


def compare_reference_render(reference_analysis, contract, mapping, candidate_pdf, output_dir):
    """Create a diagnostic comparison; never auto-approve visual/scientific quality."""
    out = Path(output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    candidate_text = _norm(_pdf_text(candidate_pdf))
    labels = []
    for mark in contract.get("source_marks", []):
        labels.extend(mark.get("labels", []))
    labels = list(dict.fromkeys(labels))
    matched = [label for label in labels if _norm(label) in candidate_text]
    missing = [label for label in labels if _norm(label) not in candidate_text]
    text_recall = len(matched) / len(labels) if labels else 1.0

    expected_relations = contract.get("expected_relations", [])
    relation_map = mapping.get("relations", {})
    relation_coverage = (len(set(relation_map) & {e["id"] for e in expected_relations}) /
                         len(expected_relations)) if expected_relations else 1.0
    units = contract.get("visual_units", [])
    unit_map = mapping.get("visual_units", {})
    unit_coverage = (len(set(unit_map) & {u["id"] for u in units}) / len(units)) if units else 1.0

    source_image = Image.open(reference_analysis["crop_path"]).convert("RGB")
    candidate_image = _render_pdf_page(candidate_pdf)
    left = _fit(source_image, 1000, 560)
    right = _fit(candidate_image, 1000, 560)
    label_h, gap = 42, 24
    board = Image.new("RGB", (left.width + right.width + gap, max(left.height, right.height) + label_h), "white")
    draw = ImageDraw.Draw(board)
    draw.text((0, 10), "SOURCE REFERENCE", fill=(20, 20, 20))
    draw.text((left.width + gap, 10), "EDITABLE CANDIDATE", fill=(20, 20, 20))
    board.paste(left, (0, label_h))
    board.paste(right, (left.width + gap, label_h))
    comparison_path = out / "source_candidate_comparison.png"
    board.save(comparison_path)

    resized_candidate = candidate_image.resize(source_image.size, Image.Resampling.LANCZOS)
    diff = ImageChops.difference(source_image, resized_candidate)
    diff_path = out / "pixel_difference_diagnostic.png"
    diff.save(diff_path)

    decision = "candidate_for_visual_review"
    if missing or relation_coverage < 1 or unit_coverage < 1:
        decision = "needs_revision"
    return {
        "schema_version": "r2-visual-critic-1.0",
        "decision": decision,
        "text_coverage": {"required_labels": labels, "matched": matched, "missing": missing,
                          "recall": round(text_recall, 4)},
        "topology": {"expected_relations": len(expected_relations),
                     "mapped_relations": len(relation_map), "coverage": round(relation_coverage, 4)},
        "visual_units": {"expected": len(units), "mapped": len(unit_map),
                         "coverage": round(unit_coverage, 4)},
        "source_style_inventory": reference_analysis.get("style_inventory", {}),
        "geometry_note": "Pixel difference is diagnostic only; geometry and scientific topology require source-mapped review.",
        "comparison_image": str(comparison_path),
        "pixel_difference_image": str(diff_path),
        "visual_review": {"status": "pending", "reviewer_role": None,
                          "note": "Automated comparison cannot approve scientific meaning or visual fidelity."},
    }
