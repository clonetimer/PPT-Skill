#!/usr/bin/env python3
"""Rendering tests for R2.1 semantic composition skeletons."""
from __future__ import annotations

import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from pptx import Presentation

from render_composition_skeleton_v2_1 import render_skeleton
from validate_composition_plan_v2_1 import CompositionPlanError, ROOT

FIXTURE = ROOT / "dist/skill_tests/heldout_cases/R2_HO_33_composition_plan_v2_1.json"


class CompositionSkeletonV21Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_draft_plan_cannot_render_as_final(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(CompositionPlanError, "production drawing is blocked"):
                render_skeleton(self.plan, Path(tmp) / "out.pptx", Path(tmp) / "out.svg")

    def test_review_only_render_contains_full_canvas_geometry_and_connectors(self):
        with tempfile.TemporaryDirectory() as tmp:
            pptx_path = Path(tmp) / "review.pptx"
            svg_path = Path(tmp) / "review.svg"
            result = render_skeleton(self.plan, pptx_path, svg_path, review_only=True)
            self.assertFalse(result["drawing_allowed"])
            self.assertTrue(result["review_only"])
            svg = ET.parse(svg_path)
            root = svg.getroot()
            self.assertEqual(root.attrib["width"], "1600")
            self.assertEqual(root.attrib["height"], "868")
            ns = {"svg": "http://www.w3.org/2000/svg"}
            rects = root.findall("svg:rect", ns)
            # Background is rect 0; first panel is rect 1. Old R2 renderer emitted width ~39 px.
            first_panel_width = float(rects[1].attrib["width"])
            first_panel_x = float(rects[1].attrib["x"])
            self.assertGreater(first_panel_width, 500)
            self.assertGreater(first_panel_x, 4)
            self.assertEqual(len(root.findall("svg:polyline", ns)), 20)

            deck = Presentation(pptx_path)
            shapes = list(deck.slides[0].shapes)
            self.assertGreater(len(shapes), 45)
            self.assertTrue(pptx_path.is_file())

    def test_review_render_is_labelled_as_skeleton_not_final(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = render_skeleton(
                self.plan, Path(tmp) / "review.pptx", Path(tmp) / "review.svg", review_only=True
            )
            self.assertEqual(result["render_kind"], "semantic_composition_skeleton_not_final_figure")


if __name__ == "__main__":
    unittest.main()
