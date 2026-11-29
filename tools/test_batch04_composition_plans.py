#!/usr/bin/env python3
"""Validate the four B04 source-aligned composition plans against frozen source hashes."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from validate_composition_plan_v2_2 import ROOT, validate_plan

MANIFEST = ROOT / "dist/skill_tests/batch04/B04_source_manifest.json"
PLANS = ROOT / "dist/skill_tests/batch04/plans"
PLAN_FILES = {
    "B04-33": PLANS / "B04_33_MBRANET_FIG2_composition_plan_v2_2.json",
    "B04-34": PLANS / "B04_34_EDGE_AWARE_GNN_FIG2_composition_plan_v2_2.json",
    "B04-35": PLANS / "B04_35_LLM_MULTI_AGENT_SURVEY_FIG1_composition_plan_v2_2.json",
    "B04-36": PLANS / "B04_36_HYBRID_BAYESIAN_PINN_FIG1_composition_plan_v2_2.json",
}


class Batch04CompositionPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.cases = {case["case_id"]: case for case in cls.manifest["cases"]}

    def test_four_plans_exist_and_match_four_themes(self):
        self.assertEqual(set(PLAN_FILES), set(self.cases))
        for path in PLAN_FILES.values():
            self.assertTrue(path.is_file(), path)

    def test_each_plan_passes_r2_2_schema_and_remains_review_only(self):
        rejected = json.loads((PLANS.parent / "B04_user_rejection_20261129.json").read_text(encoding="utf-8"))
        frozen = {c["case_id"]: c["composition_sha256"] for c in rejected["cases"]}
        for case_id, path in PLAN_FILES.items():
            plan = json.loads(path.read_text(encoding="utf-8"))
            result = validate_plan(plan)
            self.assertIn(result["status"], ("draft", "rejected"))
            if plan["composition_sha256"] == frozen[case_id]:
                self.assertEqual(result["status"], "rejected")
            self.assertFalse(result["drawing_allowed"])
            self.assertGreater(result["semantic_marks"], 5)
            self.assertGreater(result["connectors"], 3)
            undersized = [
                mark["id"] for mark in plan["composition"]["skeleton_marks"]
                if mark.get("label") and mark["kind"] != "source_crop"
                and mark.get("font_size", 0) < 8.5
            ]
            self.assertEqual(undersized, [], f"{case_id} has labels below the 8.5 pt skeleton floor")

    def test_source_pdf_and_crop_hashes_match_frozen_manifest(self):
        for case_id, path in PLAN_FILES.items():
            plan = json.loads(path.read_text(encoding="utf-8"))
            source = plan["source"]
            manifest_case = self.cases[case_id]
            self.assertEqual(source["source_pdf_sha256"], manifest_case["source_pdf_sha256"])
            self.assertEqual(source["source_crop_sha256"], manifest_case["source_figure_sha256"])
            self.assertEqual(source["source_image_width"], manifest_case["source_image_dimensions"][0])
            self.assertEqual(source["source_image_height"], manifest_case["source_image_dimensions"][1])
            self.assertTrue(manifest_case["source_hashes_frozen"])

    def test_no_case_reuses_another_cases_source(self):
        pdf_hashes = [self.cases[c]["source_pdf_sha256"] for c in PLAN_FILES]
        crop_hashes = [self.cases[c]["source_figure_sha256"] for c in PLAN_FILES]
        self.assertEqual(len(set(pdf_hashes)), 4)
        self.assertEqual(len(set(crop_hashes)), 4)


if __name__ == "__main__":
    unittest.main()
