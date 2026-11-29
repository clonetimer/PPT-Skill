#!/usr/bin/env python3
"""R2.2 source-aligned semantic composition validation tests."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from validate_composition_plan_v2_2 import CompositionPlanError, ROOT, canonical_digest, validate_plan
from render_composition_skeleton_v2_2 import render_skeleton

FIXTURE = ROOT / "dist/skill_tests/heldout_cases/R2_HO_33_composition_plan_v2_2.json"


class R22CompositionPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_source_aligned_plan_is_valid_but_remains_draft(self):
        result = validate_plan(self.plan)
        self.assertEqual(result["status"], "draft")
        self.assertEqual(result["panels"], 6)
        self.assertEqual(result["semantic_marks"], 64)
        self.assertEqual(result["connectors"], 35)
        self.assertFalse(result["drawing_allowed"])

    def test_draft_blocks_production_drawing(self):
        with self.assertRaisesRegex(CompositionPlanError, "production drawing is blocked"):
            validate_plan(self.plan, require_approved=True)

    def test_stale_composition_hash_fails(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["skeleton_marks"][0]["bbox_norm"][0] += 0.01
        with self.assertRaisesRegex(CompositionPlanError, "composition_sha256 mismatch"):
            validate_plan(changed)

    def test_mark_must_remain_inside_declared_panel(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["skeleton_marks"][0]["bbox_norm"] = [0.8, 0.8, 0.1, 0.1]
        changed["composition_sha256"] = canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "outside its panel"):
            validate_plan(changed)

    def test_connector_must_start_inside_declared_panel(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["connectors"][0]["points_norm"][0] = [0.95, 0.95]
        changed["composition_sha256"] = canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "does not start"):
            validate_plan(changed)

    def test_every_panel_has_source_specific_marks(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["skeleton_marks"] = [
            m for m in changed["composition"]["skeleton_marks"] if m["panel_id"] != "panel_rag"
        ]
        changed["composition_sha256"] = canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "source-specific marks"):
            validate_plan(changed)


class R22CompositionRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_draft_cannot_render_as_final(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(CompositionPlanError, "production drawing is blocked"):
                render_skeleton(self.plan, Path(tmp)/"x.pptx", Path(tmp)/"x.svg")

    def test_review_only_render_contains_native_objects_and_all_routes(self):
        with tempfile.TemporaryDirectory() as tmp:
            pptx_path = Path(tmp)/"review.pptx"
            svg_path = Path(tmp)/"review.svg"
            source_path = Path(tmp)/"source.png"
            Image.new("RGB", (2198, 1192), "white").save(source_path)
            result = render_skeleton(self.plan, pptx_path, svg_path, review_only=True, source_image_path=source_path)
            self.assertTrue(result["review_only"])
            self.assertFalse(result["drawing_allowed"])
            svg = svg_path.read_text(encoding="utf-8")
            self.assertIn('width="1600"', svg)
            self.assertIn('height="868"', svg)
            self.assertEqual(svg.count("marker-end="), 33)
            self.assertIn("Low-Rank", svg)
            self.assertIn("RAG</text>", svg)
            self.assertIn("Database", svg)
            self.assertIn("Query", svg)
            self.assertIn("Retrieve", svg)
            self.assertIn("Alignment", svg)
            self.assertIn("Concatenate", svg)
            self.assertIn("Multi-head", svg)
            from pptx import Presentation
            deck = Presentation(pptx_path)
            shapes = list(deck.slides[0].shapes)
            self.assertGreater(len(shapes), 140)
            self.assertEqual(sum(1 for shape in shapes if shape.shape_type == 13), 4)
            self.assertEqual(svg.count("data:image/png;base64,"), 4)
            self.assertTrue(pptx_path.is_file())

    def test_source_footer_labels_are_rendered(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, svg_path = Path(tmp)/"review.pptx", Path(tmp)/"review.svg"
            source_path = Path(tmp)/"source.png"
            Image.new("RGB", (2198, 1192), "white").save(source_path)
            render_skeleton(self.plan, Path(tmp)/"review.pptx", svg_path, review_only=True, source_image_path=source_path)
            svg = svg_path.read_text(encoding="utf-8")
            self.assertIn(">Multimodal</text>", svg)
            self.assertIn(">Time-series</text>", svg)
            self.assertNotIn("Central LM hub and PHM tasks</text>", svg)


if __name__ == "__main__":
    unittest.main()
