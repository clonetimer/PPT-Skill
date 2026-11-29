#!/usr/bin/env python3
"""Mutation tests for the composition-first gate, including the AF3 negative case."""
from __future__ import annotations

import copy
import json
import unittest

from validate_composition_plan_v2 import CompositionPlanError, ROOT, validate_plan


FIXTURE = ROOT / "dist/skill_tests/heldout_failures/AF3_Figure2_composition_plan_negative.json"


class CompositionPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_negative_fixture_is_structurally_valid_but_not_approved(self):
        result = validate_plan(self.plan)
        self.assertEqual(result["status"], "rejected")
        self.assertFalse(result["drawing_allowed"])

    def test_rejected_plan_blocks_drawing(self):
        with self.assertRaisesRegex(CompositionPlanError, "drawing is blocked"):
            validate_plan(self.plan, require_approved=True)

    def test_stale_composition_hash_fails(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["panels"][0]["bbox_norm"][0] += 0.01
        with self.assertRaisesRegex(CompositionPlanError, "composition_sha256 is stale"):
            validate_plan(changed)

    def test_reading_order_must_cover_all_panels(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["reading_order"].pop()
        changed["composition_sha256"] = __import__("validate_composition_plan_v2").canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "reading_order"):
            validate_plan(changed)

    def test_panel_must_stay_inside_canvas(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["panels"][0]["bbox_norm"] = [0.8, 0.8, 0.4, 0.4]
        changed["composition_sha256"] = __import__("validate_composition_plan_v2").canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "out-of-canvas"):
            validate_plan(changed)

    def test_approved_plan_requires_source_pdf_and_crop_hashes(self):
        changed = copy.deepcopy(self.plan)
        changed["review"]["status"] = "approved"
        changed["source"]["source_verified"] = True
        for panel in changed["composition"]["panels"]:
            panel["source_bbox_status"] = "source_verified"
        changed["composition_sha256"] = __import__("validate_composition_plan_v2").canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "source PDF and crop SHA-256"):
            validate_plan(changed)

    def test_hierarchy_must_cover_every_panel_once(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["visual_hierarchy"]["primary"].append("panel_b")
        changed["composition_sha256"] = __import__("validate_composition_plan_v2").canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "visual_hierarchy"):
            validate_plan(changed)


if __name__ == "__main__":
    unittest.main()
