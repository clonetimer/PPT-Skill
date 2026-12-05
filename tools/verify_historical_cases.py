#!/usr/bin/env python3
"""Fail closed on historical asset drift; never certify scientific/visual approval."""
from __future__ import annotations

import collections
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
EXPECTED = {"review_record_only": 1, "vector_svg": 6,
            "native_candidate_pptx": 71, "comparison_pptx_only": 1}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(root: Path):
    root = root.resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    records = manifest["records"]
    require(manifest["schema"] == "ppt-skill-historical-recovery-v1", "schema")
    require(manifest["case_range"] == [1, 79], "case range")
    require([r["case"] for r in records] == list(range(1, 80)), "case identity/order")
    counts = collections.Counter(r["kind"] for r in records)
    require(dict(counts) == EXPECTED == manifest["counts"], "artifact classifications")
    require(records[0]["status"] == "original_not_recovered" and "path" not in records[0],
            "Case 01 must remain review-only")
    require(records[26]["kind"] == "comparison_pptx_only", "Case 27 comparison-only")
    require(records[78]["status"] == "not_approved", "Case 79 must remain not approved")
    require(len(records[78].get("historical_variants", [])) == 2, "Case 79 history missing")
    require((root / "review/20-case-review.md").is_file(), "review record missing")
    require((root / "INDEX.md").is_file(), "index missing")
    seen = set()
    for r in records:
        prefix = f"case_{r['case']:03d}"
        require((root / prefix / "README.md").is_file(), f"missing {prefix} README")
        for item in [r, *r.get("historical_variants", [])]:
            if "path" not in item:
                require(item is r and r["case"] == 1, "missing asset path")
                continue
            rel = PurePosixPath(item["path"])
            require(not rel.is_absolute() and ".." not in rel.parts and
                    rel.parts[0] == prefix and str(rel) not in seen,
                    f"unsafe or duplicate path: {rel}")
            seen.add(str(rel))
            path = root.joinpath(*rel.parts)
            require(path.is_file() and path.resolve().is_relative_to(root), f"missing asset: {rel}")
            raw = path.read_bytes()
            require(len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() == item["sha256"],
                    f"SHA-256/size mismatch: {rel}")
            if item is not r:
                require(item["status"] == "historical_not_approved", f"history status: {rel}")
            if path.suffix.lower() == ".svg":
                require(r["kind"] == "vector_svg", f"unexpected SVG: {rel}")
                require(ET.fromstring(raw).tag.split("}")[-1] == "svg", f"invalid SVG: {rel}")
            elif path.suffix.lower() == ".pptx":
                with ZipFile(path) as archive:
                    require(archive.testzip() is None, f"invalid PPTX ZIP: {rel}")
                    require("ppt/presentation.xml" in archive.namelist(), f"not PPTX: {rel}")
                    slides = [n for n in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
                    shapes = collections.Counter(node.tag for n in slides for node in ET.fromstring(archive.read(n)).iter())
                    native = sum(shapes[NS + t] for t in ("sp", "cxnSp", "graphicFrame"))
                    if item is r:
                        require((len(slides), native, shapes[NS + "pic"]) ==
                                (r["slides"], r["native_shapes"], r["pictures"]),
                                f"OOXML shape/slide mismatch: {rel}")
                        require((native > 0) == (r["kind"] == "native_candidate_pptx"), f"native status: {rel}")
            else:
                raise ValueError(f"unsupported historical asset: {rel}")
    require(len(seen) == 80, "expected 78 primary files + two historic variants")
    dirs = {p.name for p in root.glob("case_*") if p.is_dir()}
    require(dirs == {f"case_{i:03d}" for i in range(1, 80)}, "case directories")
    print(f"Historical archive PASS: {len(records)} records, {len(seen)} original files, {dict(counts)}")
    print("Integrity/OOXML structure only; no scientific or visual acceptance claimed.")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1] / "examples")
