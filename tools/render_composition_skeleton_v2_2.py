#!/usr/bin/env python3
"""Render the R2.2 source-aligned, semantic composition skeleton."""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
from io import BytesIO
from pathlib import Path

from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.util import Inches, Pt

from validate_composition_plan_v2_2 import validate_plan


def rgb(value):
    return RGBColor.from_string(value.lstrip("#"))


def add_line(slide, x1, y1, x2, y2, color="#66747A", width=0.9, dashed=False):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = rgb(color)
    shape.line.width = Pt(width)
    if dashed:
        shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    return shape


def add_arrow(slide, points, color="#66747A", width=0.9):
    if len(points) < 2:
        return
    x2, y2 = points[-1]
    x1, y1 = points[-2]
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-5:
        return
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    bx, by = x2 - ux * 0.095, y2 - uy * 0.095
    add_line(slide, x2, y2, bx + px * 0.038, by + py * 0.038, color, width)
    add_line(slide, x2, y2, bx - px * 0.038, by - py * 0.038, color, width)


def add_text(slide, text, x, y, w, h, size=8, bold=False, align="center", color="#26343A", font="Times New Roman"):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.012)
    frame.margin_right = Inches(0.012)
    frame.margin_top = Inches(0.005)
    frame.margin_bottom = Inches(0.005)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, line in enumerate(text.split("\n")):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        para.space_before = Pt(0)
        para.space_after = Pt(0)
        run = para.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
    return shape


def add_shape(slide, shape_type, x, y, w, h, fill="#FFFFFF", stroke="#52646A", sw=0.9, dashed=False):
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(stroke)
    shape.line.width = Pt(sw)
    if dashed:
        shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    return shape


def add_polyline(slide, pts, color="#52646A", width=0.9):
    for a, b in zip(pts[:-1], pts[1:]):
        add_line(slide, a[0], a[1], b[0], b[1], color, width)


def render_custom(slide, mark, x, y, w, h, font_size, fill, stroke, dashed, source_image=None):
    kind = mark["kind"]
    label = mark.get("label", "")
    sw = mark.get("stroke_width", 0.8)
    if kind == "source_crop":
        if source_image is None:
            raise ValueError(f"source image is required for source crop mark {mark['id']}")
        sx, sy, ex, ey = mark["source_bbox_px"]
        crop = source_image.crop((sx, sy, ex, ey))
        buffer = BytesIO()
        crop.save(buffer, format="PNG")
        buffer.seek(0)
        # Match SVG preserveAspectRatio: never stretch an actual source asset.
        cw, ch = crop.size
        scale = min(w / cw, h / ch)
        iw, ih = cw * scale, ch * scale
        slide.shapes.add_picture(buffer, Inches(x + (w-iw)/2), Inches(y + (h-ih)/2), width=Inches(iw), height=Inches(ih))
        return
    if kind == "text":
        add_text(slide, label, x, y, w, h, mark.get("font_size", 8), mark.get("bold", False), mark.get("align", "center"), color=mark.get("text_color", "#26343A"))
        return
    if kind in {"rect", "round_rect", "ellipse", "diamond", "parallelogram", "trapezoid", "cube"}:
        shape_type = {
            "rect":MSO_SHAPE.RECTANGLE,
            "round_rect":MSO_SHAPE.ROUNDED_RECTANGLE,
            "ellipse":MSO_SHAPE.OVAL,
            "diamond":MSO_SHAPE.DIAMOND,
            "parallelogram":MSO_SHAPE.PARALLELOGRAM,
            "trapezoid":MSO_SHAPE.TRAPEZOID,
            "cube":MSO_SHAPE.CUBE,
        }[kind]
        shape = add_shape(slide, shape_type, x, y, w, h, fill, stroke, sw, dashed)
        if label:
            add_text(slide, label, x + 0.015, y + 0.008, w - 0.03, h - 0.016,
                     mark.get("font_size", font_size), mark.get("bold", False), mark.get("align", "center"))
        return

    # Source-specific icons are constructed from native PowerPoint lines and shapes.
    if kind == "waveform":
        pts = [(x+w*t, y+h*v) for t,v in [(0,.58),(.13,.58),(.24,.24),(.34,.84),(.45,.10),(.56,.76),(.68,.45),(.79,.58),(1,.58)]]
        add_polyline(slide, pts, stroke, 1.4)
    elif kind == "matrix":
        rows=3; cols=3; gap=w*0.035; cw=(w-gap*(cols-1))/cols; ch=(h-gap*(rows-1))/rows
        for r in range(rows):
            for c in range(cols):
                active = r == c
                add_shape(slide, MSO_SHAPE.RECTANGLE, x+c*(cw+gap), y+r*(ch+gap), cw, ch,
                          "#E7A7C7" if active else "#FFFFFF", stroke, 0.45)
    elif kind == "bracket":
        add_line(slide,x+w*.75,y+h*.04,x+w*.75,y+h*.96,stroke,1.1)
        add_line(slide,x+w*.75,y+h*.04,x+w*.30,y+h*.04,stroke,1.1)
        add_line(slide,x+w*.75,y+h*.96,x+w*.30,y+h*.96,stroke,1.1)
    elif kind == "document":
        add_shape(slide,MSO_SHAPE.RECTANGLE,x+w*.18,y+h*.03,w*.62,h*.90,fill,stroke,0.8,dashed)
        add_line(slide,x+w*.58,y+h*.03,x+w*.80,y+h*.25,stroke,0.8)
        add_line(slide,x+w*.58,y+h*.03,x+w*.58,y+h*.25,stroke,0.8)
        add_line(slide,x+w*.58,y+h*.25,x+w*.80,y+h*.25,stroke,0.8)
        for yy in [.48,.63,.78]:
            add_line(slide,x+w*.29,y+h*yy,x+w*.68,y+h*yy,stroke,0.55)
    elif kind == "database":
        shape=add_shape(slide,MSO_SHAPE.CAN,x+w*.18,y+h*.08,w*.64,h*.80,fill,stroke,0.9)
        add_text(slide,"DB",x+w*.18,y+h*.26,w*.64,h*.35,6.5,True)
    elif kind == "brain":
        # Compact node-and-branch glyph, not a decorative blob.
        circles=[(.25,.30),(.48,.16),(.72,.30),(.30,.62),(.58,.58),(.78,.70)]
        for a,b in [((.25,.30),(.48,.16)),((.48,.16),(.72,.30)),((.25,.30),(.30,.62)),((.30,.62),(.58,.58)),((.58,.58),(.78,.70)),((.72,.30),(.58,.58))]:
            add_line(slide,x+w*a[0],y+h*a[1],x+w*b[0],y+h*b[1],stroke,0.65)
        for cx,cy in circles:
            add_shape(slide,MSO_SHAPE.OVAL,x+w*cx-.018,y+h*cy-.018,.036,.036,fill,stroke,0.6)
    elif kind == "robot":
        add_line(slide,x+w*.50,y+h*.05,x+w*.50,y+h*.22,stroke,1.0)
        add_shape(slide,MSO_SHAPE.OVAL,x+w*.44,y+h*.00,w*.12,h*.12,fill,stroke,0.8)
        add_shape(slide,MSO_SHAPE.ROUNDED_RECTANGLE,x+w*.18,y+h*.20,w*.64,h*.64,fill,stroke,1.0)
        add_shape(slide,MSO_SHAPE.RECTANGLE,x+w*.06,y+h*.38,w*.12,h*.26,fill,stroke,0.8)
        add_shape(slide,MSO_SHAPE.RECTANGLE,x+w*.82,y+h*.38,w*.12,h*.26,fill,stroke,0.8)
        for cx in [.37,.63]:
            add_shape(slide,MSO_SHAPE.OVAL,x+w*cx-w*.045,y+h*.43,w*.09,h*.09,stroke,stroke,0.4)
        add_line(slide,x+w*.35,y+h*.68,x+w*.65,y+h*.68,stroke,0.9)
    elif kind == "image_icon":
        add_shape(slide,MSO_SHAPE.ROUNDED_RECTANGLE,x+w*.03,y+h*.10,w*.94,h*.80,fill,stroke,0.8)
        add_shape(slide,MSO_SHAPE.OVAL,x+w*.20,y+h*.25,w*.15,h*.15,stroke,stroke,0.4)
        add_shape(slide,MSO_SHAPE.ISOSCELES_TRIANGLE,x+w*.34,y+h*.48,w*.45,h*.35,stroke,stroke,0.4)
    elif kind == "chat_bubble":
        add_shape(slide,MSO_SHAPE.ROUNDED_RECTANGLE,x+w*.03,y+h*.05,w*.82,h*.72,fill,stroke,0.8)
        add_line(slide,x+w*.58,y+h*.77,x+w*.48,y+h*.96,stroke,0.8)
        add_line(slide,x+w*.48,y+h*.96,x+w*.68,y+h*.77,stroke,0.8)
    elif kind == "stack":
        for i,c in enumerate(["#E9E4C0","#E9CBEA","#D6E9D3"]):
            add_shape(slide,MSO_SHAPE.RECTANGLE,x+i*w*.27,y+h*.06,w*.22,h*.88,c,stroke,0.55)
    if label:
        add_text(slide,label,x,y+h*.72,w,h*.25,mark.get("font_size",6.5),mark.get("bold",False))


def render_skeleton(plan, pptx_path: Path, svg_path: Path, review_only=False, source_image_path: Path | None = None):
    gate = validate_plan(plan, require_approved=not review_only)
    if plan["review"]["status"] != "approved" and not review_only:
        raise ValueError("draft plan is review-only; production drawing is blocked")
    width = 13.333
    height = width / plan["canvas"]["aspect_ratio"]
    comp = plan["composition"]
    panels = {p["id"]:p for p in comp["panels"]}
    source_image = Image.open(source_image_path).convert("RGB") if source_image_path else None
    prs=Presentation()
    prs.slide_width=Inches(width)
    prs.slide_height=Inches(height)
    prs.core_properties.title=f"R2.2 source-aligned composition skeleton — {plan['figure_id']}"
    prs.core_properties.subject="Review-only semantic skeleton; not a final scientific reproduction"
    slide=prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb=RGBColor(255,255,255)

    # Draw source-aligned panel frames and title bands.
    for panel_id in comp["reading_order"]:
        panel=panels[panel_id]
        x,y,w,h=panel["bbox_norm"]
        X,Y,W,H=x*width,y*height,w*width,h*height
        if panel["frame_style"]=="solid":
            frame=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(X),Inches(Y),Inches(W),Inches(H))
            frame.fill.solid();frame.fill.fore_color.rgb=RGBColor(255,255,255)
            frame.line.color.rgb=rgb("#33474B");frame.line.width=Pt(1.05)
        elif panel.get("draw_side_rules", True):
            add_line(slide,X,Y,X,Y+H,"#33474B",1.05)
            add_line(slide,X+W,Y,X+W,Y+H,"#33474B",1.05)
        if panel["title_position"]=="top":
            add_text(slide,panel["purpose"],X+.04,Y+.008,W-.08,.045,11.5,True,font="Times New Roman")
            add_line(slide,X,Y+.064,X+W,Y+.064,"#33474B",0.95)
        elif panel["title_position"]=="bottom":
            add_line(slide,X,Y+H-.060,X+W,Y+H-.060,"#33474B",0.95)
            add_text(slide,panel["purpose"],X+.04,Y+H-.058,W-.08,.052,12,True,font="Times New Roman")

    # Source-specific marks, each composed of native editable shapes/text.
    for mark in comp["skeleton_marks"]:
        x,y,w,h=mark["bbox_norm"]
        render_custom(
            slide,mark,x*width,y*height,w*width,h*height,
            mark.get("font_size",7.5),mark.get("fill","#FFFFFF"),
            mark.get("stroke","#52646A"),mark.get("dashed",False),source_image
        )


    # Connectors are drawn after nodes so routes remain visible across translucent/filled group containers.
    for connector in comp["connectors"]:
        pts=[(x*width,y*height) for x,y in connector["points_norm"]]
        dashed=connector.get("dashed",False)
        for a,b in zip(pts[:-1],pts[1:]):
            add_line(slide,a[0],a[1],b[0],b[1],connector.get("color","#66747A"),connector.get("width",0.8),dashed)
        if connector["arrow_end"]:
            add_arrow(slide,pts,connector.get("color","#66747A"),connector.get("width",0.8))


    # Same geometry in SVG preview, scaled to the full canvas.
    svg_w,svg_h=1600,round(1600/plan["canvas"]["aspect_ratio"])
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}">',
         '<rect width="100%" height="100%" fill="#FFFFFF"/>']
    sx=lambda x:x*svg_w
    sy=lambda y:y*svg_h
    for panel_id in comp["reading_order"]:
        panel=panels[panel_id];x,y,w,h=panel["bbox_norm"]
        if panel["frame_style"]=="solid":
            svg.append(f'<rect x="{sx(x):.2f}" y="{sy(y):.2f}" width="{sx(w):.2f}" height="{sy(h):.2f}" fill="none" stroke="#33474B" stroke-width="1.2"/>')
        elif panel.get("draw_side_rules", True):
            svg.append(f'<path d="M {sx(x):.2f} {sy(y):.2f} V {sy(y+h):.2f} M {sx(x+w):.2f} {sy(y):.2f} V {sy(y+h):.2f}" fill="none" stroke="#33474B" stroke-width="1.2"/>')
        if panel["title_position"]=="top":
            svg.append(f'<text x="{sx(x+w/2):.2f}" y="{sy(y+.043):.2f}" text-anchor="middle" font-family="Times New Roman,serif" font-size="15" font-weight="bold" fill="#26343A">{html.escape(panel["purpose"])}</text>')
            svg.append(f'<path d="M {sx(x):.2f} {sy(y+.064):.2f} H {sx(x+w):.2f}" stroke="#33474B" stroke-width="1"/>')
        elif panel["title_position"]=="bottom":
            svg.append(f'<path d="M {sx(x):.2f} {sy(y+h-.060):.2f} H {sx(x+w):.2f}" stroke="#33474B" stroke-width="1"/>')
            svg.append(f'<text x="{sx(x+w/2):.2f}" y="{sy(y+h-.018):.2f}" text-anchor="middle" font-family="Times New Roman,serif" font-size="16" font-weight="bold" fill="#26343A">{html.escape(panel["purpose"])}</text>')
    for mark in comp["skeleton_marks"]:
        x,y,w,h=mark["bbox_norm"];X,Y,W,H=sx(x),sy(y),sx(w),sy(h)
        kind=mark["kind"];fill=mark.get("fill","#FFFFFF");stroke=mark.get("stroke","#52646A")
        dash=' stroke-dasharray="5 4"' if mark.get("dashed") else ""
        sw=1.2
        label=mark.get("label","")
        if kind == "source_crop":
            if source_image is None:
                raise ValueError(f"source image is required for source crop mark {mark['id']}")
            sx0, sy0, ex0, ey0 = mark["source_bbox_px"]
            crop = source_image.crop((sx0, sy0, ex0, ey0))
            buf = BytesIO()
            crop.save(buf, format="PNG")
            data = base64.b64encode(buf.getvalue()).decode("ascii")
            svg.append(f'<image x="{X:.2f}" y="{Y:.2f}" width="{W:.2f}" height="{H:.2f}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{data}"/>')
        elif kind in {"rect","round_rect","ellipse","diamond","parallelogram","trapezoid","cube"}:
            if kind=="ellipse":
                svg.append(f'<ellipse cx="{X+W/2:.2f}" cy="{Y+H/2:.2f}" rx="{W/2:.2f}" ry="{H/2:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
            elif kind=="diamond":
                pts=f"{X+W/2:.2f},{Y:.2f} {X+W:.2f},{Y+H/2:.2f} {X+W/2:.2f},{Y+H:.2f} {X:.2f},{Y+H/2:.2f}"
                svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
            elif kind=="parallelogram":
                pts=f"{X+W*.18:.2f},{Y:.2f} {X+W:.2f},{Y:.2f} {X+W*.82:.2f},{Y+H:.2f} {X:.2f},{Y+H:.2f}"
                svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
            elif kind=="trapezoid":
                pts=f"{X+W*.18:.2f},{Y:.2f} {X+W*.82:.2f},{Y:.2f} {X+W:.2f},{Y+H:.2f} {X:.2f},{Y+H:.2f}"
                svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
            elif kind=="cube":
                svg.append(f'<rect x="{X:.2f}" y="{Y+H*.25:.2f}" width="{W*.72:.2f}" height="{H*.75:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
                svg.append(f'<polygon points="{X:.2f},{Y+H*.25:.2f} {X+W*.25:.2f},{Y:.2f} {X+W:.2f},{Y:.2f} {X+W*.72:.2f},{Y+H*.25:.2f}" fill="#F7F7F7" stroke="{stroke}" stroke-width="{sw}"/>')
                svg.append(f'<polygon points="{X+W*.72:.2f},{Y+H*.25:.2f} {X+W:.2f},{Y:.2f} {X+W:.2f},{Y+H*.75:.2f} {X+W*.72:.2f},{Y+H:.2f}" fill="#E6E9EA" stroke="{stroke}" stroke-width="{sw}"/>')
            else:
                rx=8 if kind=="round_rect" else 0
                svg.append(f'<rect x="{X:.2f}" y="{Y:.2f}" width="{W:.2f}" height="{H:.2f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
            if label:
                fs=mark.get("font_size",7.5)*120/72
                lines=label.split("\n");base=Y+H/2-(len(lines)-1)*fs*.58
                tsp="".join(f'<tspan x="{X+W/2:.2f}" dy="{0 if i==0 else fs*1.15:.2f}">{html.escape(line)}</tspan>' for i,line in enumerate(lines))
                svg.append(f'<text x="{X+W/2:.2f}" y="{base:.2f}" text-anchor="middle" font-family="Times New Roman,serif" font-size="{fs:.2f}" font-weight="{ "bold" if mark.get("bold") else "normal" }" fill="#26343A">{tsp}</text>')
        elif kind=="text":
            fs=mark.get("font_size",8)*120/72
            anchor={"left":"start","center":"middle","right":"end"}[mark.get("align","center")]
            tx=X+4 if anchor=="start" else X+W/2 if anchor=="middle" else X+W-4
            lines=label.split("\n");base=Y+H/2-(len(lines)-1)*fs*.58
            tsp="".join(f'<tspan x="{tx:.2f}" dy="{0 if i==0 else fs*1.15:.2f}">{html.escape(line)}</tspan>' for i,line in enumerate(lines))
            svg.append(f'<text x="{tx:.2f}" y="{base:.2f}" text-anchor="{anchor}" font-family="Times New Roman,serif" font-size="{fs:.2f}" font-weight="{ "bold" if mark.get("bold") else "normal" }" fill="{mark.get("text_color", "#26343A")}">{tsp}</text>')
        elif kind=="waveform":
            pts=" ".join(f"{X+W*t:.2f},{Y+H*v:.2f}" for t,v in [(0,.58),(.13,.58),(.24,.24),(.34,.84),(.45,.10),(.56,.76),(.68,.45),(.79,.58),(1,.58)])
            svg.append(f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="2.0"/>')
        elif kind=="matrix":
            gap=W*.035;cw=(W-gap*2)/3;ch=(H-gap*2)/3
            for r in range(3):
                for c in range(3):
                    svg.append(f'<rect x="{X+c*(cw+gap):.2f}" y="{Y+r*(ch+gap):.2f}" width="{cw:.2f}" height="{ch:.2f}" fill="{ "#E7A7C7" if r==c else "#FFFFFF" }" stroke="{stroke}" stroke-width=".8"/>')
        elif kind=="bracket":
            svg.append(f'<path d="M {X+W*.75:.2f} {Y+H*.04:.2f} V {Y+H*.96:.2f} M {X+W*.75:.2f} {Y+H*.04:.2f} H {X+W*.30:.2f} M {X+W*.75:.2f} {Y+H*.96:.2f} H {X+W*.30:.2f}" fill="none" stroke="{stroke}" stroke-width="1.5"/>')
        elif kind=="document":
            svg.append(f'<path d="M {X+W*.18:.2f} {Y+H*.03:.2f} H {X+W*.58:.2f} L {X+W*.80:.2f} {Y+H*.25:.2f} V {Y+H*.93:.2f} H {X+W*.18:.2f} Z M {X+W*.58:.2f} {Y+H*.03:.2f} V {Y+H*.25:.2f} H {X+W*.80:.2f}" fill="none" stroke="{stroke}" stroke-width="1.2"/>')
            for yy in [.48,.63,.78]:
                svg.append(f'<path d="M {X+W*.29:.2f} {Y+H*yy:.2f} H {X+W*.68:.2f}" stroke="{stroke}" stroke-width=".8"/>')
        elif kind=="database":
            svg.append(f'<ellipse cx="{X+W/2:.2f}" cy="{Y+H*.18:.2f}" rx="{W*.32:.2f}" ry="{H*.13:.2f}" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.1"/>')
            svg.append(f'<path d="M {X+W*.18:.2f} {Y+H*.18:.2f} V {Y+H*.82:.2f} Q {X+W/2:.2f} {Y+H*1.04:.2f} {X+W*.82:.2f} {Y+H*.82:.2f} V {Y+H*.18:.2f}" fill="none" stroke="{stroke}" stroke-width="1.1"/>')
            svg.append(f'<path d="M {X+W*.18:.2f} {Y+H*.5:.2f} Q {X+W/2:.2f} {Y+H*.7:.2f} {X+W*.82:.2f} {Y+H*.5:.2f}" fill="none" stroke="{stroke}" stroke-width=".8"/>')
            if label: svg.append(f'<text x="{X+W/2:.2f}" y="{Y+H*1.1:.2f}" text-anchor="middle" font-size="10" font-family="Times New Roman,serif">{html.escape(label)}</text>')
        elif kind=="brain":
            pts=[(.25,.30),(.48,.16),(.72,.30),(.30,.62),(.58,.58),(.78,.70)]
            for a,b in [((.25,.30),(.48,.16)),((.48,.16),(.72,.30)),((.25,.30),(.30,.62)),((.30,.62),(.58,.58)),((.58,.58),(.78,.70)),((.72,.30),(.58,.58))]:
                svg.append(f'<path d="M {X+W*a[0]:.2f} {Y+H*a[1]:.2f} L {X+W*b[0]:.2f} {Y+H*b[1]:.2f}" stroke="{stroke}" stroke-width="1"/>')
            for cx,cy in pts:
                svg.append(f'<circle cx="{X+W*cx:.2f}" cy="{Y+H*cy:.2f}" r="2.8" fill="#FFFFFF" stroke="{stroke}" stroke-width=".8"/>')
            if label:
                svg.append(f'<text x="{X+W/2:.2f}" y="{Y+H*1.1:.2f}" text-anchor="middle" font-size="10" font-family="Times New Roman,serif">{html.escape(label)}</text>')
        elif kind=="robot":
            svg.append(f'<path d="M {X+W*.5:.2f} {Y+H*.18:.2f} V {Y+H*.05:.2f}" stroke="{stroke}" stroke-width="2"/>')
            svg.append(f'<circle cx="{X+W*.5:.2f}" cy="{Y+H*.04:.2f}" r="{W*.06:.2f}" fill="#FFFFFF" stroke="{stroke}"/>')
            svg.append(f'<rect x="{X+W*.18:.2f}" y="{Y+H*.2:.2f}" width="{W*.64:.2f}" height="{H*.64:.2f}" rx="4" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.4"/>')
            for cx in [.37,.63]: svg.append(f'<circle cx="{X+W*cx:.2f}" cy="{Y+H*.48:.2f}" r="{W*.045:.2f}" fill="{stroke}"/>')
            svg.append(f'<path d="M {X+W*.35:.2f} {Y+H*.68:.2f} H {X+W*.65:.2f}" stroke="{stroke}" stroke-width="1.4"/>')
        elif kind=="image_icon":
            svg.append(f'<rect x="{X+W*.03:.2f}" y="{Y+H*.1:.2f}" width="{W*.94:.2f}" height="{H*.8:.2f}" rx="3" fill="none" stroke="{stroke}" stroke-width="1.1"/>')
            svg.append(f'<circle cx="{X+W*.28:.2f}" cy="{Y+H*.33:.2f}" r="{W*.075:.2f}" fill="none" stroke="{stroke}" stroke-width="1"/>')
            svg.append(f'<path d="M {X+W*.15:.2f} {Y+H*.82:.2f} L {X+W*.42:.2f} {Y+H*.48:.2f} L {X+W*.62:.2f} {Y+H*.72:.2f} L {X+W*.78:.2f} {Y+H*.53:.2f} L {X+W*.9:.2f} {Y+H*.82:.2f} Z" fill="none" stroke="{stroke}" stroke-width="1"/>')
        elif kind=="chat_bubble":
            svg.append(f'<rect x="{X+W*.03:.2f}" y="{Y+H*.05:.2f}" width="{W*.82:.2f}" height="{H*.72:.2f}" rx="5" fill="none" stroke="{stroke}" stroke-width="1.1"/>')
            svg.append(f'<path d="M {X+W*.58:.2f} {Y+H*.77:.2f} L {X+W*.48:.2f} {Y+H*.96:.2f} L {X+W*.68:.2f} {Y+H*.77:.2f}" fill="none" stroke="{stroke}" stroke-width="1.1"/>')
        elif kind=="stack":
            for i,c in enumerate(["#E9E4C0","#E9CBEA","#D6E9D3"]):
                svg.append(f'<rect x="{X+i*W*.27:.2f}" y="{Y+H*.06:.2f}" width="{W*.22:.2f}" height="{H*.88:.2f}" fill="{c}" stroke="{stroke}" stroke-width=".8"/>')
    for connector in comp["connectors"]:
        pts=" ".join(f"{sx(x):.2f},{sy(y):.2f}" for x,y in connector["points_norm"])
        marker=' marker-end="url(#arrow)"' if connector["arrow_end"] else ""
        dash=' stroke-dasharray="5 4"' if connector.get("dashed") else ""
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{connector.get("color","#66747A")}" stroke-width="{connector.get("width",0.8)*1.4:.2f}" stroke-linecap="round" stroke-linejoin="round"{marker}{dash}/>')
    svg.insert(1,'<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="none" stroke="#66747A" stroke-width="1.1"/></marker></defs>')
    svg.append("</svg>")
    pptx_path.parent.mkdir(parents=True,exist_ok=True)
    svg_path.parent.mkdir(parents=True,exist_ok=True)
    prs.save(pptx_path)
    svg_path.write_text("\n".join(svg),encoding="utf-8")
    return {**gate,"pptx":str(pptx_path),"svg":str(svg_path),"render_kind":"source_aligned_semantic_skeleton_not_final_figure","review_only":True}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("plan",type=Path)
    parser.add_argument("--pptx",type=Path,required=True)
    parser.add_argument("--svg",type=Path,required=True)
    parser.add_argument("--review-only",action="store_true")
    parser.add_argument("--source-image",type=Path)
    args=parser.parse_args()
    plan=json.loads(args.plan.read_text(encoding="utf-8"))
    result=render_skeleton(plan,args.pptx,args.svg,review_only=args.review_only,source_image_path=args.source_image)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
