#!/usr/bin/env python3
"""Region-aligned visual diagnostics for source figure vs rendered reconstruction.

All metrics are diagnostics only. They cannot override scientific/topology review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def crop_norm(image: Image.Image, bbox):
    x, y, w, h = bbox
    W, H = image.size
    box = (
        max(0, round(x * W)),
        max(0, round(y * H)),
        min(W, round((x + w) * W)),
        min(H, round((y + h) * H)),
    )
    if box[2] <= box[0] or box[3] <= box[1]:
        raise ValueError(f"invalid normalized crop: {bbox}")
    return image.crop(box)


def _ssim(a: np.ndarray, b: np.ndarray) -> float:
    a = a.astype(np.float64)
    b = b.astype(np.float64)
    mu_a, mu_b = a.mean(), b.mean()
    var_a, var_b = a.var(), b.var()
    cov = ((a - mu_a) * (b - mu_b)).mean()
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    score = ((2 * mu_a * mu_b + c1) * (2 * cov + c2)) / (
        (mu_a ** 2 + mu_b ** 2 + c1) * (var_a + var_b + c2)
    )
    return float(np.clip(score, 0.0, 1.0))


def _edge_f1(a: Image.Image, b: Image.Image) -> float:
    ea = np.asarray(a.filter(ImageFilter.FIND_EDGES).convert("L"), dtype=np.uint8)
    eb = np.asarray(b.filter(ImageFilter.FIND_EDGES).convert("L"), dtype=np.uint8)
    ta = max(18, float(np.percentile(ea, 82)))
    tb = max(18, float(np.percentile(eb, 82)))
    ma, mb = ea >= ta, eb >= tb
    tp = int(np.logical_and(ma, mb).sum())
    fp = int(np.logical_and(~ma, mb).sum())
    fn = int(np.logical_and(ma, ~mb).sum())
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    return float(2 * precision * recall / (precision + recall)) if precision + recall else 0.0


def compare_region(source: Image.Image, render: Image.Image, region: dict) -> dict:
    a = crop_norm(source, region["source_bbox_norm"]).convert("RGB")
    b = crop_norm(render, region["target_bbox_norm"]).convert("RGB")
    b = b.resize(a.size, Image.Resampling.LANCZOS)
    aa = np.asarray(a, dtype=np.float64)
    bb = np.asarray(b, dtype=np.float64)
    mae = float(np.abs(aa - bb).mean() / 255.0)
    gray_a = np.asarray(a.convert("L"), dtype=np.float64)
    gray_b = np.asarray(b.convert("L"), dtype=np.float64)
    return {
        "id": region["id"],
        "source_size": list(a.size),
        "render_size_before_alignment": list(crop_norm(render, region["target_bbox_norm"]).size),
        "metrics": {
            "mae": mae,
            "ssim": _ssim(gray_a, gray_b),
            "edge_f1": _edge_f1(a, b),
        },
        "status": "diagnostic_only",
    }


def run(record_path: Path, source_path: Path, render_path: Path, output_path: Path) -> dict:
    record = json.loads(record_path.read_text(encoding="utf-8"))
    source = Image.open(source_path).convert("RGB")
    render = Image.open(render_path).convert("RGB")
    regions = [compare_region(source, render, r) for r in record["render_comparison"]["regions"]]
    result = {
        "schema_version": "visual-diagnostics.v1",
        "figure_id": record["figure_id"],
        "source_sha256": sha256(source_path),
        "render_sha256": sha256(render_path),
        "metrics_policy": "diagnostic_only",
        "warning": "Pixel metrics do not validate scientific semantics, topology, missing operators, or editability. They cannot override human academic review.",
        "regions": regions,
        "overall_status": "diagnostic_only",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--render", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.record, args.source, args.render, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
