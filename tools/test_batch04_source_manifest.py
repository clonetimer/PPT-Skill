#!/usr/bin/env python3
"""Static checks for the four-case B04 source manifest."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "dist/skill_tests/batch04/B04_source_manifest.json"


class Batch04ManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_exactly_four_cases_cover_the_four_agreed_themes(self):
        cases = self.data["cases"]
        self.assertEqual(len(cases), 4)
        self.assertEqual(
            {case["theme"] for case in cases},
            {"neural_networks", "knowledge_graphs", "large_language_models", "mathematical_physics_fusion"},
        )

    def test_case_ids_and_dois_are_unique(self):
        cases = self.data["cases"]
        self.assertEqual(len({c["case_id"] for c in cases}), 4)
        self.assertEqual(len({c["paper"]["doi"] for c in cases}), 4)

    def test_each_case_has_a_real_figure_and_source_pdf(self):
        for case in self.data["cases"]:
            self.assertGreaterEqual(case["figure"]["number"], 1)
            self.assertTrue(case["figure"]["caption_anchor"])
            self.assertTrue(case["paper"]["pdf_url"].startswith("https://"))
            for fallback in case.get("pdf_fallback_urls", []):
                self.assertTrue(fallback.startswith("https://"))
            for image_url in case.get("source_figure_image_urls", []):
                self.assertTrue(image_url.startswith("https://"))
            self.assertTrue(case["paper"]["publisher_url"].startswith("https://"))

    def test_each_case_has_semantic_and_topology_checks(self):
        for case in self.data["cases"]:
            self.assertGreaterEqual(len(case["visual_grammar"]), 4)
            self.assertGreaterEqual(len(case["hard_checks"]), 4)

    def test_license_state_is_explicit(self):
        for case in self.data["cases"]:
            self.assertTrue(case["paper"]["license"])
            self.assertTrue(case["paper"]["license_url"].startswith("https://"))
            self.assertEqual(case["source_status"], "source_verified")


if __name__ == "__main__":
    unittest.main()
