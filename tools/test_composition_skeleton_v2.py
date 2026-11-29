#!/usr/bin/env python3
"""Tests for the composition skeleton renderer and its fail-closed behavior."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from render_composition_skeleton_v2 import render_skeleton
from validate_composition_plan_v2 import CompositionPlanError, ROOT, canonical_digest


FIXTURE = ROOT / "dist/skill_tests/heldout_failures/AF3_Figure2_composition_plan_negative.json"


class CompositionSkeletonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.negative = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_rejected_plan_cannot_render_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(CompositionPlanError, "drawing is blocked"):
                render_skeleton(self.negative, Path(tmp) / "out.pptx", Path(tmp) / "out.svg")

    def test_rejected_plan_can_only_render_in_diagnostic_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = render_skeleton(
                self.negative, Path(tmp) / "negative.pptx", Path(tmp) / "negative.svg",
                allow_rejected=True,
            )
            self.assertTrue(result["rejected_diagnostic_only"])
            self.assertEqual(result["render_kind"], "composition_skeleton_not_final_figure")
            self.assertTrue((Path(tmp) / "negative.pptx").is_file())
            self.assertTrue((Path(tmp) / "negative.svg").is_file())

    def test_approved_synthetic_plan_renders(self):
        plan = copy.deepcopy(self.negative)
        plan["source"]["source_verified"] = True
        plan["source"]["source_pdf_sha256"] = "a" * 64
        plan["source"]["source_crop_sha256"] = "b" * 64
        for panel in plan["composition"]["panels"]:
            panel["source_bbox_status"] = "source_verified"
        plan["review"] = {
            "status": "approved", "reviewer": "Synthetic test reviewer",
            "review_date": "2026-11-29", "evidence": ["Synthetic unit test only"],
            "reasons": [],
        }
        plan["composition_sha256"] = canonical_digest(plan["composition"])
        with tempfile.TemporaryDirectory() as tmp:
            result = render_skeleton(
                plan, Path(tmp) / "approved.pptx", Path(tmp) / "approved.svg"
            )
            self.assertTrue(result["drawing_allowed"])
            self.assertFalse(result["rejected_diagnostic_only"])

    def test_output_is_a_composition_skeleton_not_a_final_figure(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = render_skeleton(
                self.negative, Path(tmp) / "negative.pptx", Path(tmp) / "negative.svg",
                allow_rejected=True,
            )
            self.assertEqual(result["render_kind"], "composition_skeleton_not_final_figure")


if __name__ == "__main__":
    unittest.main()
