#!/usr/bin/env python3
"""Render a neutral, low-detail whole-figure composition skeleton for review."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from validate_composition_plan_v2 import validate_plan


def _add_text(slide, text, x, y, w, h, size, color, bold=False, align="left"):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.025)
    frame.margin_right = Inches(0.025)
    frame.margin_top = Inches(0.01)
    frame.margin_bottom = Inches(0.01)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
    paragraph.space_before = Pt(0)
    paragraph.space_after = Pt(0)
    run = paragraph.add_run()
    run.text = text
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor.from_string(color.lstrip("#"))
    return shape


def render_skeleton(plan: dict, pptx_path: Path, svg_path: Path, allow_rejected: bool = False) -> dict:
    gate = validate_plan(plan, require_approved=not allow_rejected)
    width = 13.333
    height = width / plan["canvas"]["aspect_ratio"]
    composition = plan["composition"]
    panels = {panel["id"]: panel for panel in composition["panels"]}

    presentation = Presentation()
    presentation.slide_width = Inches(width)
    presentation.slide_height = Inches(height)
    presentation.core_properties.title = f"Composition skeleton — {plan['figure_id']}"
    presentation.core_properties.subject = "Low-detail composition review; not a scientific figure"
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * 120:.0f}" height="{height * 120:.0f}" viewBox="0 0 {width * 120:.0f} {height * 120:.0f}">',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
    ]
    for order, panel_id in enumerate(composition["reading_order"], start=1):
        panel = panels[panel_id]
        x, y, w, h = panel["bbox_norm"]
        x_in, y_in, w_in, h_in = x * width, y * height, w * width, h * height
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x_in), Inches(y_in), Inches(w_in), Inches(h_in))
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(255, 255, 255)
        box.line.color.rgb = RGBColor(65, 75, 82)
        box.line.width = Pt(1.0)

        pad = min(0.12, max(0.035, min(w_in, h_in) * 0.07))
        title_h = min(0.32, max(0.16, h_in * 0.24))
        meta_h = min(0.20, max(0.11, h_in * 0.15))
        claim_y = y_in + pad + title_h + meta_h
        claim_h = max(0.12, h_in - (claim_y - y_in) - pad)
        title_size = max(7.0, min(12.0, h_in * 7.5))
        meta_size = max(5.5, min(8.0, h_in * 4.8))
        claim_size = max(5.5, min(9.0, h_in * 5.0))
        title = f"{order:02d}  {panel_id}  |  {panel['purpose']}"
        meta = f"Priority {panel['priority']}  ·  density {panel['density_target']}  ·  {panel['alignment_group']}"
        _add_text(slide, title, x_in + pad, y_in + pad, max(0.1, w_in - 2 * pad), title_h, title_size, "#222222", True)
        _add_text(slide, meta, x_in + pad, y_in + pad + title_h, max(0.1, w_in - 2 * pad), meta_h, meta_size, "#626D75")
        _add_text(slide, panel["primary_claim"], x_in + pad, claim_y, max(0.1, w_in - 2 * pad), claim_h, claim_size, "#30383D")

        sx, sy, sw, sh = x * 120, y * 120, w * 120, h * 120
        svg.append(f'<rect x="{sx:.2f}" y="{sy:.2f}" width="{sw:.2f}" height="{sh:.2f}" fill="#FFFFFF" stroke="#414B52" stroke-width="1.4"/>')
        svg.append(f'<text x="{sx + pad * 120:.2f}" y="{sy + pad * 120 + title_size * 1.35:.2f}" font-family="Arial,sans-serif" font-size="{title_size * 120 / 72:.2f}" font-weight="700" fill="#222222">{html.escape(title)}</text>')
        svg.append(f'<text x="{sx + pad * 120:.2f}" y="{sy + pad * 120 + (title_h + meta_h) * 120 * 0.84:.2f}" font-family="Arial,sans-serif" font-size="{meta_size * 120 / 72:.2f}" fill="#626D75">{html.escape(meta)}</text>')
        svg.append(f'<text x="{sx + pad * 120:.2f}" y="{sy + pad * 120 + (title_h + meta_h + max(0.12, claim_h * 0.55)) * 120:.2f}" font-family="Arial,sans-serif" font-size="{claim_size * 120 / 72:.2f}" fill="#30383D">{html.escape(panel["primary_claim"])}</text>')

    svg.append("</svg>")
    pptx_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(pptx_path)
    svg_path.write_text("\n".join(svg), encoding="utf-8")
    return {
        **gate,
        "pptx": str(pptx_path),
        "svg": str(svg_path),
        "render_kind": "composition_skeleton_not_final_figure",
        "rejected_diagnostic_only": plan["review"]["status"] == "rejected",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("--pptx", type=Path, required=True)
    parser.add_argument("--svg", type=Path, required=True)
    parser.add_argument("--allow-rejected", action="store_true", help="Diagnostic export only; watermark status remains in metadata.")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    result = render_skeleton(plan, args.pptx, args.svg, allow_rejected=args.allow_rejected)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
