#!/usr/bin/env python3
"""Render an editable, semantic composition skeleton for R2.1 review."""
from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from validate_composition_plan_v2_1 import validate_plan


def _rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value.lstrip("#"))


def _add_line(slide, x1, y1, x2, y2, color="#626D75", width_pt=1.2):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = _rgb(color)
    shape.line.width = Pt(width_pt)
    return shape


def _add_arrowhead(slide, points, color="#626D75", width_pt=1.2):
    if len(points) < 2:
        return
    x2, y2 = points[-1]
    x1, y1 = points[-2]
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    head_len, half_width = 0.10, 0.045
    bx, by = x2 - ux * head_len, y2 - uy * head_len
    _add_line(slide, x2, y2, bx + px * half_width, by + py * half_width, color, width_pt)
    _add_line(slide, x2, y2, bx - px * half_width, by - py * half_width, color, width_pt)


def _fill_text_frame(frame, label, font_size=9, bold=False):
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.035)
    frame.margin_right = Inches(0.035)
    frame.margin_top = Inches(0.015)
    frame.margin_bottom = Inches(0.015)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    for index, line in enumerate(label.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.space_before = Pt(0)
        paragraph.space_after = Pt(0)
        run = paragraph.add_run()
        run.text = line
        run.font.name = "Arial"
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = _rgb("#30383D")


def render_skeleton(plan: dict, pptx_path: Path, svg_path: Path, review_only: bool = False) -> dict:
    gate = validate_plan(plan, require_approved=not review_only)
    status = plan["review"]["status"]
    if status != "approved" and not review_only:
        raise ValueError("draft/rejected plans may only be rendered in review-only mode")

    width = 13.333
    height = width / plan["canvas"]["aspect_ratio"]
    comp = plan["composition"]
    panels = {panel["id"]: panel for panel in comp["panels"]}
    presentation = Presentation()
    presentation.slide_width = Inches(width)
    presentation.slide_height = Inches(height)
    presentation.core_properties.title = f"Composition skeleton — {plan['figure_id']}"
    presentation.core_properties.subject = "R2.1 semantic composition skeleton; not a final scientific figure"
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)

    # Whole-figure panel geometry; the central hub has a stronger neutral outline.
    for order, panel_id in enumerate(comp["reading_order"], start=1):
        panel = panels[panel_id]
        x, y, w, h = panel["bbox_norm"]
        frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x * width), Inches(y * height), Inches(w * width), Inches(h * height))
        frame.fill.solid()
        frame.fill.fore_color.rgb = RGBColor(255, 255, 255)
        primary = panel["priority"] == 1
        frame.line.color.rgb = _rgb("#313A40" if primary else "#626D75")
        frame.line.width = Pt(2.2 if primary else 1.0)
        title = slide.shapes.add_textbox(
            Inches(x * width + 0.10), Inches(y * height + 0.035),
            Inches(max(0.3, w * width - 0.20)), Inches(0.25)
        )
        _fill_text_frame(title.text_frame, f"{order:02d}  {panel['purpose']}", font_size=10 if primary else 9, bold=True)

    # Typed routes are drawn before the semantic marks so arrowheads remain visible.
    for connector in comp["connectors"]:
        points = [(x * width, y * height) for x, y in connector["points_norm"]]
        for a, b in zip(points[:-1], points[1:]):
            _add_line(slide, a[0], a[1], b[0], b[1])
        if connector["arrow_end"]:
            _add_arrowhead(slide, points)

    for mark in comp["skeleton_marks"]:
        x, y, w, h = mark["bbox_norm"]
        shape_type = {"rect":MSO_SHAPE.RECTANGLE,"ellipse":MSO_SHAPE.OVAL,"diamond":MSO_SHAPE.DIAMOND}[mark["kind"]]
        shape = slide.shapes.add_shape(shape_type, Inches(x * width), Inches(y * height), Inches(w * width), Inches(h * height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
        central = mark["semantic_role"] == "central_model"
        shape.line.color.rgb = _rgb("#313A40" if central else "#626D75")
        shape.line.width = Pt(1.8 if central else 1.0)
        font_size = max(6.5, min(9.5, min(w * width, h * height) * 11.5))
        _fill_text_frame(shape.text_frame, mark["label"], font_size=font_size, bold=central or mark["semantic_role"] == "task_outputs")

    # SVG geometry uses the full canvas width and height; all coordinates are normalized.
    svg_w, svg_h = round(width * 120), round(height * 120)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}">',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="none" stroke="#626D75" stroke-width="1.1"/></marker></defs>',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>'
    ]
    for order, panel_id in enumerate(comp["reading_order"], start=1):
        panel = panels[panel_id]
        x, y, w, h = panel["bbox_norm"]
        sx, sy, sw, sh = x * svg_w, y * svg_h, w * svg_w, h * svg_h
        primary = panel["priority"] == 1
        stroke = "#313A40" if primary else "#626D75"
        stroke_width = 2.4 if primary else 1.2
        svg.append(f'<rect x="{sx:.2f}" y="{sy:.2f}" width="{sw:.2f}" height="{sh:.2f}" fill="#FFFFFF" stroke="{stroke}" stroke-width="{stroke_width}"/>')
        title_size = 14 if primary else 12
        svg.append(f'<text x="{sx+12:.2f}" y="{sy+22:.2f}" font-family="Arial,sans-serif" font-size="{title_size}" font-weight="700" fill="#222222">{order:02d}  {html.escape(panel["purpose"])}</text>')

    for connector in comp["connectors"]:
        coords = [(x * svg_w, y * svg_h) for x, y in connector["points_norm"]]
        point_text = " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)
        marker = ' marker-end="url(#arrow)"' if connector["arrow_end"] else ""
        svg.append(f'<polyline points="{point_text}" fill="none" stroke="#626D75" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"{marker}/>')

    for mark in comp["skeleton_marks"]:
        x, y, w, h = mark["bbox_norm"]
        sx, sy, sw, sh = x * svg_w, y * svg_h, w * svg_w, h * svg_h
        central = mark["semantic_role"] == "central_model"
        stroke = "#313A40" if central else "#626D75"
        stroke_width = 2.0 if central else 1.2
        if mark["kind"] == "ellipse":
            svg.append(f'<ellipse cx="{sx+sw/2:.2f}" cy="{sy+sh/2:.2f}" rx="{sw/2:.2f}" ry="{sh/2:.2f}" fill="#FFFFFF" stroke="{stroke}" stroke-width="{stroke_width}"/>')
        elif mark["kind"] == "diamond":
            pts = f"{sx+sw/2:.2f},{sy:.2f} {sx+sw:.2f},{sy+sh/2:.2f} {sx+sw/2:.2f},{sy+sh:.2f} {sx:.2f},{sy+sh/2:.2f}"
            svg.append(f'<polygon points="{pts}" fill="#FFFFFF" stroke="{stroke}" stroke-width="{stroke_width}"/>')
        else:
            svg.append(f'<rect x="{sx:.2f}" y="{sy:.2f}" width="{sw:.2f}" height="{sh:.2f}" rx="2" fill="#FFFFFF" stroke="{stroke}" stroke-width="{stroke_width}"/>')
        lines = mark["label"].split("\n")
        font_size = max(9, min(15, min(sw, sh) * 0.20))
        first_y = sy + sh/2 - (len(lines)-1) * font_size * 0.58
        tspans = "".join(f'<tspan x="{sx+sw/2:.2f}" dy="{0 if i == 0 else font_size*1.15:.2f}">{html.escape(line)}</tspan>' for i,line in enumerate(lines))
        weight = "700" if mark["semantic_role"] in {"central_model","task_outputs"} else "400"
        svg.append(f'<text x="{sx+sw/2:.2f}" y="{first_y:.2f}" text-anchor="middle" font-family="Arial,sans-serif" font-size="{font_size:.2f}" font-weight="{weight}" fill="#30383D">{tspans}</text>')

    svg.append("</svg>")
    pptx_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(pptx_path)
    svg_path.write_text("\n".join(svg), encoding="utf-8")
    return {
        **gate,
        "pptx": str(pptx_path),
        "svg": str(svg_path),
        "render_kind": "semantic_composition_skeleton_not_final_figure",
        "review_only": review_only or status != "approved",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("--pptx", type=Path, required=True)
    parser.add_argument("--svg", type=Path, required=True)
    parser.add_argument("--review-only", action="store_true", help="Render draft/rejected plans for review only; never authorizes final drawing.")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    result = render_skeleton(plan, args.pptx, args.svg, review_only=args.review_only)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        raise SystemExit(f"R2.1 SKELETON RENDER BLOCKED: {exc}")
