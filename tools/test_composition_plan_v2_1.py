#!/usr/bin/env python3
"""Mutation tests for the R2.1 composition contract."""
from __future__ import annotations

import copy
import json
import unittest

from validate_composition_plan_v2_1 import CompositionPlanError, ROOT, canonical_digest, validate_plan

FIXTURE = ROOT / "dist/skill_tests/heldout_cases/R2_HO_33_composition_plan_v2_1.json"


class CompositionPlanV21Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_holdout_plan_is_valid_but_not_approved(self):
        result = validate_plan(self.plan)
        self.assertEqual(result["status"], "draft")
        self.assertEqual(result["panels"], 6)
        self.assertEqual(result["semantic_marks"], 21)
        self.assertEqual(result["connectors"], 20)
        self.assertFalse(result["drawing_allowed"])

    def test_draft_blocks_production_drawing(self):
        with self.assertRaisesRegex(CompositionPlanError, "production drawing is blocked"):
            validate_plan(self.plan, require_approved=True)

    def test_stale_composition_hash_fails(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["skeleton_marks"][0]["bbox_norm"][0] += 0.01
        with self.assertRaisesRegex(CompositionPlanError, "composition_sha256 is stale"):
            validate_plan(changed)

    def test_semantic_mark_must_stay_inside_its_panel(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["skeleton_marks"][0]["bbox_norm"] = [0.8, 0.8, 0.1, 0.1]
        changed["composition_sha256"] = canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "lies outside its declared panel"):
            validate_plan(changed)

    def test_connector_must_terminate_inside_target_panel(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["connectors"][0]["points_norm"][-1] = [0.95, 0.95]
        changed["composition_sha256"] = canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "does not end inside its target panel"):
            validate_plan(changed)

    def test_every_panel_requires_semantic_marks(self):
        changed = copy.deepcopy(self.plan)
        changed["composition"]["skeleton_marks"] = [
            m for m in changed["composition"]["skeleton_marks"] if m["panel_id"] != "panel_rag"
        ]
        changed["composition_sha256"] = canonical_digest(changed["composition"])
        with self.assertRaisesRegex(CompositionPlanError, "every panel requires"):
            validate_plan(changed)


if __name__ == "__main__":
    unittest.main()
