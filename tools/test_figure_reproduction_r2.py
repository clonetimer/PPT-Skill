"""R2 high-fidelity figure reproduction contract tests.

The baseline planner deliberately remains bounded; these tests exercise the
additional source-analysis, visual-unit, topology-mapping and visual-critic path.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import copy
import hashlib
import unittest

import fitz

from scientific_figure_plan import PlanError, plan_figure
from render_figure_spec import render
from figure_reproduction_r2 import validate_rendered_mapping
from figure_reproduction_r2 import (
    ReproductionError,
    analyze_reference_pdf,
    find_figure_bbox_from_anchors,
    validate_reproduction_contract,
    compare_reference_render,
)


def _pdf(path: Path, labels=("Input Patches", "Cross-scan", "S6 blocks")):
    doc = fitz.open()
    page = doc.new_page(width=400, height=300)
    page.draw_rect(fitz.Rect(30, 30, 370, 270), color=(0.1, 0.1, 0.1), width=1)
    page.draw_line(fitz.Point(60, 120), fitz.Point(340, 120), color=(0.8, 0.1, 0.1), width=1.2)
    for i, label in enumerate(labels):
        page.insert_text((45, 55 + i * 22), label, fontsize=11, fontname="helv")
    doc.save(path)
    doc.close()


class FigureReproductionR2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "reference.pdf"
        _pdf(self.source)
        self.analysis = analyze_reference_pdf(
            self.source, page_index=0, crop_rect=[20, 20, 380, 280],
            output_dir=self.root / "analysis",
        )
        self.contract = {
            "schema_version": "r2-figure-reproduction-1.0",
            "id": "synthetic_pairformer",
            "claim": "The Pairformer processes pair and single representations through triangle operators and residual updates.",
            "reference": {
                "path": "reference.pdf",
                "sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
                "page_index": 0,
                "crop_rect": [20, 20, 380, 280],
                "analysis_path": str(self.analysis["analysis_path"]),
            },
            "source_style": {
                "anchors": [
                    {"id": f"a{i}", "category": category, "observation": observation,
                     "evidence_locator": "PDF page 1 crop", "transfer": transfer}
                    for i, (category, observation, transfer) in enumerate([
                        ("composition", "One horizontal left-to-right composition", "Keep one dominant reading axis"),
                        ("grouping", "Three dashed processing regions", "Use open/dashed grouping only for real stages"),
                        ("glyph", "Patch grids contain indexed cells", "Represent patch order as cells, not prose"),
                        ("path", "Four red directional scan marks", "Preserve four distinct scan directions"),
                        ("operator", "Repeated S6 processing lanes", "Show independent parallel processing"),
                        ("typography", "Compact serif labels and equations", "Retain source-like math hierarchy"),
                    ], start=1)
                ]
            },
            "visual_units": [
                {"id": "root", "parent_id": None, "kind": "whole_figure",
                 "source_bbox": [0, 0, 1, 1], "reading_order": 0,
                 "semantic_role": "complete Pairformer method", "route": "native_vector",
                 "editability": "native", "risk": "high", "critical": True},
                {"id": "input", "parent_id": "root", "kind": "patch_grid",
                 "source_bbox": [0.02, 0.2, 0.12, 0.72], "reading_order": 1,
                 "semantic_role": "input patch identities", "route": "native_vector",
                 "editability": "native", "risk": "medium", "critical": True},
                {"id": "scan", "parent_id": "root", "kind": "cross_scan",
                 "source_bbox": [0.15, 0.1, 0.35, 0.9], "reading_order": 2,
                 "semantic_role": "four directional sequence expansions", "route": "native_vector",
                 "editability": "native", "risk": "high", "critical": True},
            ],
            "source_marks": [
                {"id": "input_grid", "unit_id": "input", "labels": ["Input Patches"],
                 "source_bbox": [0.02, 0.2, 0.12, 0.72], "meaning": "3x3 spatial patch identities",
                 "evidence_locator": "Figure 2", "critical": True},
                {"id": "cross_scan", "unit_id": "scan", "labels": ["Cross-scan"],
                 "source_bbox": [0.15, 0.1, 0.35, 0.9], "meaning": "four directional scan paths",
                 "evidence_locator": "Figure 2", "critical": True},
            ],
            "expected_relations": [
                {"id": "input_to_scan", "source": "input_grid", "target": "cross_scan",
                 "direction": "forward", "role": "data", "critical": True,
                 "evidence_locator": "Figure 2 left-to-right connector"}
            ],
            "unknowns": [],
        }
        self.mapping = {
            "visual_units": {
                "root": {"element_ids": ["outer_panel"], "implementation": "native_vector"},
                "input": {"element_ids": ["input_grid"], "implementation": "native_vector"},
                "scan": {"element_ids": ["scan_title", "scan_path"], "implementation": "native_vector"},
            },
            "source_marks": {
                "input_grid": {"element_ids": ["input_grid"], "labels": ["Input Patches"]},
                "cross_scan": {"element_ids": ["scan_title"], "labels": ["Cross-scan"]},
            },
            "relations": {
                "input_to_scan": {"element_ids": ["edge_input_scan"], "source": "input_grid",
                                  "target": "cross_scan", "direction": "forward", "role": "data"}
            },
        }
        self.figure_spec = {
            "elements": [
                {"id": "outer_panel", "type": "rect"},
                {"id": "input_grid", "type": "grid"},
                {"id": "scan_title", "type": "text", "text": "Cross-scan"},
                {"id": "scan_path", "type": "polyline"},
                {"id": "edge_input_scan", "type": "line"},
            ]
        }

    def tearDown(self):
        self.tmp.cleanup()

    def test_baseline_planner_rejects_af3_specific_triangle_operator(self):
        """Record the pre-R2 limitation: current 12-glyph planner has no Pairformer triangle-operator grammar."""
        source = self.root / "brief.txt"
        source.write_text("Pairformer triangle updates feed residual additions and pair-biased single attention.", encoding="utf-8")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        brief = {
            "schema_version": "1.0", "id": "af3_pairformer", "title": "Pairformer",
            "claim": "Pair and single representations are updated through triangle operations and residual paths.",
            "intent": "reconstruct", "medium": "figure",
            "canvas": {"width_in": 12, "height_in": 4},
            "evidence": [{"id": "src", "path": "brief.txt", "sha256": digest,
                          "locator": "line 1", "kind": "user_brief"}],
            "nodes": [{"id": "triangle", "kind": "triangle_update", "label": "Triangle update",
                       "params": {}, "box": [1, 1, 3, 2], "evidence": ["src"]}],
            "edges": [], "critical_edges": ["pair_to_triangle", "triangle_to_residual"], "unknowns": [],
        }
        with self.assertRaisesRegex(PlanError, "Unsupported|unsupported"):
            plan_figure(brief, self.root)

    def test_crop_can_be_located_from_source_text_anchors(self):
        crop = find_figure_bbox_from_anchors(
            self.source, 0, ["Input Patches", "Cross-scan"], padding_pt=8
        )
        self.assertEqual(crop["status"], "candidate_needs_visual_review")
        x0, y0, x1, y1 = crop["crop_rect_pt"]
        self.assertLess(x0, x1)
        self.assertLess(y0, y1)
        self.assertEqual(set(crop["anchor_matches"]), {"Input Patches", "Cross-scan"})

    def test_reference_analysis_extracts_text_vectors_and_crop(self):
        self.assertEqual(self.analysis["page_index"], 0)
        self.assertEqual(self.analysis["source_sha256"],
                         hashlib.sha256(self.source.read_bytes()).hexdigest())
        self.assertTrue(Path(self.analysis["crop_path"]).is_file())
        self.assertTrue(Path(self.analysis["analysis_path"]).is_file())
        text = " ".join(x["text"] for x in self.analysis["text_spans"])
        self.assertIn("Input Patches", text)
        self.assertGreater(self.analysis["drawing_count"], 0)

    def test_valid_reproduction_contract_and_mapping_pass(self):
        report = validate_reproduction_contract(
            self.contract, self.mapping, self.figure_spec, source_root=self.root
        )
        self.assertTrue(report["passed"])
        self.assertEqual(report["style_anchor_count"], 6)
        self.assertEqual(report["visual_unit_count"], 3)
        self.assertEqual(report["critical_relation_count"], 1)

    def test_source_style_requires_five_to_seven_distinct_anchors(self):
        bad = copy.deepcopy(self.contract)
        bad["source_style"]["anchors"] = bad["source_style"]["anchors"][:4]
        with self.assertRaisesRegex(ReproductionError, "5.*7|five|anchors"):
            validate_reproduction_contract(bad, self.mapping, self.figure_spec, self.root)

    def test_visual_unit_tree_rejects_missing_parent_and_cycles(self):
        bad = copy.deepcopy(self.contract)
        bad["visual_units"][1]["parent_id"] = "missing"
        with self.assertRaisesRegex(ReproductionError, "parent"):
            validate_reproduction_contract(bad, self.mapping, self.figure_spec, self.root)
        bad = copy.deepcopy(self.contract)
        bad["visual_units"][0]["parent_id"] = "scan"
        with self.assertRaisesRegex(ReproductionError, "cycle|root"):
            validate_reproduction_contract(bad, self.mapping, self.figure_spec, self.root)

    def test_visual_unit_bbox_must_be_normalized_and_positive(self):
        bad = copy.deepcopy(self.contract)
        bad["visual_units"][1]["source_bbox"] = [0.8, 0.2, 0.4, 0.5]
        with self.assertRaisesRegex(ReproductionError, "bbox|bounds"):
            validate_reproduction_contract(bad, self.mapping, self.figure_spec, self.root)

    def test_every_source_visual_unit_and_mark_must_map_to_output_elements(self):
        bad = copy.deepcopy(self.mapping)
        del bad["visual_units"]["scan"]
        with self.assertRaisesRegex(ReproductionError, "visual unit|mapping"):
            validate_reproduction_contract(self.contract, bad, self.figure_spec, self.root)
        bad = copy.deepcopy(self.mapping)
        del bad["source_marks"]["cross_scan"]
        with self.assertRaisesRegex(ReproductionError, "source mark|mapping"):
            validate_reproduction_contract(self.contract, bad, self.figure_spec, self.root)

    def test_mapping_cannot_reference_missing_output_element(self):
        bad = copy.deepcopy(self.mapping)
        bad["source_marks"]["input_grid"]["element_ids"] = ["not_in_figure"]
        with self.assertRaisesRegex(ReproductionError, "element"):
            validate_reproduction_contract(self.contract, bad, self.figure_spec, self.root)

    def test_critical_relation_mapping_preserves_endpoints_direction_and_role(self):
        bad = copy.deepcopy(self.mapping)
        bad["relations"]["input_to_scan"]["direction"] = "reverse"
        with self.assertRaisesRegex(ReproductionError, "direction|relation"):
            validate_reproduction_contract(self.contract, bad, self.figure_spec, self.root)
        bad = copy.deepcopy(self.mapping)
        bad["relations"]["input_to_scan"]["target"] = "input_grid"
        with self.assertRaisesRegex(ReproductionError, "endpoint|relation"):
            validate_reproduction_contract(self.contract, bad, self.figure_spec, self.root)

    def test_changed_reference_pdf_invalidates_contract(self):
        self.source.write_bytes(self.source.read_bytes() + b"changed")
        with self.assertRaisesRegex(ReproductionError, "hash|changed"):
            validate_reproduction_contract(self.contract, self.mapping, self.figure_spec, self.root)

    def test_visual_critic_separates_text_topology_and_manual_review(self):
        candidate = self.root / "candidate.pdf"
        doc = fitz.open()
        page = doc.new_page(width=400, height=300)
        page.insert_text((45, 55), "Input Patches", fontsize=11)
        doc.save(candidate)
        doc.close()
        report = compare_reference_render(
            self.analysis, self.contract, self.mapping, candidate,
            output_dir=self.root / "critic",
        )
        self.assertLess(report["text_coverage"]["recall"], 1.0)
        self.assertEqual(report["topology"]["coverage"], 1.0)
        self.assertEqual(report["visual_review"]["status"], "pending")
        self.assertTrue(Path(report["comparison_image"]).is_file())

    def test_visual_critic_never_promotes_a_candidate_to_approved(self):
        candidate = self.root / "candidate_full.pdf"
        doc = fitz.open()
        page = doc.new_page(width=400, height=300)
        for i, label in enumerate(["Input Patches", "Cross-scan"]):
            page.insert_text((45, 55 + i * 22), label, fontsize=11)
        doc.save(candidate)
        doc.close()
        report = compare_reference_render(
            self.analysis, self.contract, self.mapping, candidate,
            output_dir=self.root / "critic_full",
        )
        self.assertIn(report["decision"], {"candidate_for_visual_review", "needs_revision"})
        self.assertNotEqual(report["visual_review"]["status"], "approved")



    def test_renderer_preserves_stable_element_ids_and_mapping(self):
        spec = {
            "canvas": {"width_in": 4, "height_in": 2},
            "style": {"font": "Times New Roman"},
            "elements": [
                {"id": "panel", "type": "rect", "x": 0.2, "y": 0.2, "w": 3.5, "h": 1.5,
                 "fill": "#FFFFFF", "stroke": "#222222"},
                {"id": "title", "type": "text", "x": 0.4, "y": 0.3, "w": 1.2, "h": 0.3,
                 "text": "Input Patches", "size": 12},
                {"id": "flow", "type": "line", "x1": 1.6, "y1": 1.0, "x2": 2.4, "y2": 1.0,
                 "color": "#222222", "sw": 1.0, "arrow": True},
            ],
        }
        svg = self.root / "stable_ids.svg"
        pptx = self.root / "stable_ids.pptx"
        render(spec, svg, pptx, name_element_ids=True)
        mapping = {
            "visual_units": {"root": {"element_ids": ["panel"]}},
            "source_marks": {"title": {"element_ids": ["title"]}},
            "relations": {"flow": {"element_ids": ["flow"]}},
        }
        report = validate_rendered_mapping(pptx, mapping)
        self.assertTrue(report["passed"])
        self.assertGreaterEqual(report["actual_named_shape_count"], 4)
        # Legacy output without the opt-in cannot satisfy the R2 identity gate.
        render(spec, svg, pptx)
        with self.assertRaisesRegex(ReproductionError, "missing stable FigureSpec element identities"):
            validate_rendered_mapping(pptx, mapping)

if __name__ == "__main__":
    unittest.main()
