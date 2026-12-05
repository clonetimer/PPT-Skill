"""Evidence extraction for a selected figure region in a research PDF.

The output is a reviewable inventory, not a semantic interpretation. PDF text,
vector drawings and image regions remain candidates until a source contract is
reviewed by a person.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import math
import json
from pathlib import Path
from typing import Iterable

import fitz


class ReferenceAnalysisError(ValueError):
    """The requested PDF page/crop cannot be analyzed."""


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _rect_values(rect: fitz.Rect) -> list[float]:
    return [round(float(v), 3) for v in (rect.x0, rect.y0, rect.x1, rect.y1)]


def _color(value):
    if value is None:
        return None
    if isinstance(value, (tuple, list)):
        try:
            vals = [max(0, min(255, round(float(v) * 255))) for v in value[:3]]
            return "#" + "".join(f"{v:02X}" for v in vals)
        except (TypeError, ValueError):
            return None
    return str(value)


def _intersects(a: fitz.Rect, b: fitz.Rect) -> bool:
    return a.intersects(b) and not a.intersect(b).is_empty


def analyze_reference_pdf(pdf_path, page_index: int, crop_rect: Iterable[float], output_dir) -> dict:
    """Extract a figure crop, PDF text spans, vector drawing and image candidates.

    crop_rect is [x0, y0, x1, y1] in PDF points, not pixels.
    """
    path = Path(pdf_path).resolve()
    out = Path(output_dir).resolve()
    if not path.is_file():
        raise ReferenceAnalysisError(f"source PDF does not exist: {path}")
    crop_rect = list(crop_rect)
    if len(crop_rect) != 4:
        raise ReferenceAnalysisError("crop_rect must contain x0, y0, x1, y1")
    clip = fitz.Rect(*[float(v) for v in crop_rect])
    if clip.is_empty or not all(math.isfinite(v) for v in _rect_values(clip)):
        raise ReferenceAnalysisError("crop_rect must be a finite positive rectangle")
    out.mkdir(parents=True, exist_ok=True)

    try:
        doc = fitz.open(path)
    except Exception as exc:
        raise ReferenceAnalysisError(f"cannot open PDF: {exc}") from exc
    try:
        if page_index < 0 or page_index >= len(doc):
            raise ReferenceAnalysisError(f"page_index {page_index} outside PDF with {len(doc)} pages")
        page = doc[page_index]
        page_rect = page.rect
        if not page_rect.contains(clip):
            raise ReferenceAnalysisError("crop_rect must be fully inside the selected PDF page")

        text_spans = []
        fonts = Counter()
        font_sizes = []
        for block in page.get_text("dict", clip=clip).get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = str(span.get("text", "")).strip()
                    if not text:
                        continue
                    bbox = fitz.Rect(span.get("bbox", (0, 0, 0, 0)))
                    fonts[str(span.get("font", "unknown"))] += len(text)
                    font_sizes.append(round(float(span.get("size", 0)), 3))
                    text_spans.append({
                        "text": text,
                        "bbox": _rect_values(bbox),
                        "font": str(span.get("font", "unknown")),
                        "size_pt": round(float(span.get("size", 0)), 3),
                        "color": f"#{int(span.get('color', 0)):06X}",
                        "flags": int(span.get("flags", 0)),
                    })

        drawings = []
        stroke_colors = Counter()
        fill_colors = Counter()
        line_widths = []
        for drawing in page.get_drawings():
            rect = fitz.Rect(drawing.get("rect", (0, 0, 0, 0)))
            if not _intersects(rect, clip):
                continue
            stroke = _color(drawing.get("color"))
            fill = _color(drawing.get("fill"))
            if stroke:
                stroke_colors[stroke] += 1
            if fill:
                fill_colors[fill] += 1
            width = drawing.get("width")
            if width is not None:
                line_widths.append(round(float(width), 3))
            drawings.append({
                "bbox": _rect_values(rect),
                "type": str(drawing.get("type", "unknown")),
                "stroke": stroke,
                "fill": fill,
                "width_pt": round(float(width), 3) if width is not None else None,
                "item_count": len(drawing.get("items", [])),
                "close_path": bool(drawing.get("closePath", False)),
            })

        image_regions = []
        try:
            for image in page.get_image_info(xrefs=True):
                rect = fitz.Rect(image.get("bbox", (0, 0, 0, 0)))
                if _intersects(rect, clip):
                    image_regions.append({
                        "bbox": _rect_values(rect),
                        "width_px": int(image.get("width", 0)),
                        "height_px": int(image.get("height", 0)),
                        "xref": int(image.get("xref", 0)),
                    })
        except Exception:
            image_regions = []

        crop_path = out / "reference_crop.png"
        pix = page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=clip, alpha=False)
        pix.save(crop_path)

        result = {
            "schema_version": "r2-reference-analysis-1.0",
            "source_path": str(path),
            "source_sha256": _sha(path),
            "page_index": int(page_index),
            "page_count": len(doc),
            "page_size_pt": [round(page_rect.width, 3), round(page_rect.height, 3)],
            "crop_rect_pt": _rect_values(clip),
            "crop_path": str(crop_path),
            "text_spans": text_spans,
            "drawing_count": len(drawings),
            "drawings": drawings,
            "image_count": len(image_regions),
            "image_regions": image_regions,
            "style_inventory": {
                "font_character_counts": dict(fonts),
                "font_size_pt_min": min(font_sizes) if font_sizes else None,
                "font_size_pt_max": max(font_sizes) if font_sizes else None,
                "stroke_color_counts": dict(stroke_colors),
                "fill_color_counts": dict(fill_colors),
                "line_width_pt_values": sorted(set(line_widths)),
            },
            "ocr_status": "pdf_text_layer_extracted" if text_spans else "no_pdf_text_layer_in_crop",
            "limitations": [
                "Text/vector extraction is candidate evidence, not semantic interpretation.",
                "No OCR was run on raster-only labels in this crop.",
                "Drawing paths are not promoted to semantic nodes or directed relations.",
            ],
        }
        analysis_path = out / "reference_analysis.json"
        result["analysis_path"] = str(analysis_path)
        analysis_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return result
    finally:
        doc.close()


def find_figure_bbox_from_anchors(pdf_path, page_index: int, anchor_terms, padding_pt: float = 12.0):
    """Locate a figure crop from visible PDF text anchors; return evidence, not semantics.

    Every requested term must be found on the selected page. The union is padded
    and clipped to the page. A reviewer must still inspect the resulting crop.
    """
    path = Path(pdf_path).resolve()
    if not path.is_file():
        raise ReferenceAnalysisError(f"source PDF does not exist: {path}")
    if not isinstance(anchor_terms, (list, tuple)) or not anchor_terms:
        raise ReferenceAnalysisError("anchor_terms must be a nonempty list")
    if not isinstance(padding_pt, (int, float)) or not math.isfinite(padding_pt) or padding_pt < 0:
        raise ReferenceAnalysisError("padding_pt must be a finite nonnegative number")
    doc = fitz.open(path)
    try:
        if page_index < 0 or page_index >= len(doc):
            raise ReferenceAnalysisError(f"page_index {page_index} outside PDF with {len(doc)} pages")
        page = doc[page_index]
        matches = {}
        rects = []
        for term in anchor_terms:
            if not isinstance(term, str) or not term.strip():
                raise ReferenceAnalysisError("each anchor term must be nonempty text")
            found = page.search_for(term)
            if not found:
                raise ReferenceAnalysisError(f"figure crop anchor not found on page: {term}")
            matches[term] = [_rect_values(r) for r in found]
            rects.extend(found)
        union = fitz.Rect(rects[0])
        for rect in rects[1:]:
            union |= rect
        padded = fitz.Rect(union.x0 - padding_pt, union.y0 - padding_pt,
                           union.x1 + padding_pt, union.y1 + padding_pt)
        padded &= page.rect
        if padded.is_empty:
            raise ReferenceAnalysisError("anchor-derived crop is empty")
        return {
            "page_index": int(page_index),
            "anchor_terms": list(anchor_terms),
            "anchor_matches": matches,
            "padding_pt": float(padding_pt),
            "crop_rect_pt": _rect_values(padded),
            "status": "candidate_needs_visual_review",
        }
    finally:
        doc.close()
