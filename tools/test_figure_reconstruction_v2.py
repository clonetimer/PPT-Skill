#!/usr/bin/env python3
"""Tests for recursive reconstruction record validation and visual diagnostics."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from validate_figure_reconstruction_v2 import ReconstructionRecordError, validate_record
from compare_figure_render_v2 import run as compare_run


def sample_record():
    units = [
        {"id":"root","parent_id":None,"kind":"figure","source_bbox_norm":[0,0,1,1],"semantic_type":"figure","visual_grammar":"multi-panel","critical":True,"child_ids":["panel_a"]},
        {"id":"panel_a","parent_id":"root","kind":"panel","source_bbox_norm":[0,0,1,1],"semantic_type":"panel","visual_grammar":"single panel","critical":False,"child_ids":["node_a","node_b"]},
        {"id":"node_a","parent_id":"panel_a","kind":"atomic","source_bbox_norm":[.1,.2,.2,.2],"semantic_type":"encoder","visual_grammar":"trapezoid","critical":True,"child_ids":[]},
        {"id":"node_b","parent_id":"panel_a","kind":"atomic","source_bbox_norm":[.6,.2,.2,.2],"semantic_type":"decoder","visual_grammar":"round_rect","critical":True,"child_ids":[]}
    ]
    nodes = [
        {"id":"a","visual_unit_id":"node_a","semantic_type":"encoder","ports":[{"id":"out","direction":"out","relative_xy":[1,.5]}]},
        {"id":"b","visual_unit_id":"node_b","semantic_type":"decoder","ports":[{"id":"in","direction":"in","relative_xy":[0,.5]}]}
    ]
    edge={"id":"e1","source_node_id":"a","target_node_id":"b","source_port_id":"out","target_port_id":"in","relation":"feature_flow","direction":"forward","critical":True,"source_evidence":"source arrow"}
    mappings=[
        {"source_unit_id":"node_a","source_bbox_norm":[.1,.2,.2,.2],"semantic_type":"encoder","visual_grammar":"trapezoid","figure_spec_element_ids":["el_a"],"implementation":"native_shape","editability":"fully_editable","review_status":"passed"},
        {"source_unit_id":"node_b","source_bbox_norm":[.6,.2,.2,.2],"semantic_type":"decoder","visual_grammar":"round_rect","figure_spec_element_ids":["el_b"],"implementation":"native_shape","editability":"fully_editable","review_status":"passed"}
    ]
    return {
      "schema_version":"2.0.0","figure_id":"synthetic_test",
      "source":{"source_pdf_sha256":"a"*64,"source_crop_sha256":"b"*64,"page_index":0,"crop_bbox_px":[0,0,100,100],"source_image_dimensions":[100,100],"license":"CC BY 4.0"},
      "style_anchors":[{"id":"s1","dimension":"composition","observation":"left to right","render_expectation":"preserve order","priority":1}],
      "visual_unit_tree":{"root_id":"root","units":units},
      "topology_graph":{"nodes":nodes,"source_edges":[edge],"reconstructed_edges":[edge],"critical_edge_ids":["e1"]},
      "element_mappings":mappings,"assets":[],
      "render_comparison":{"source_image_path":"source.png","render_image_path":"render.png","regions":[{"id":"whole","source_bbox_norm":[0,0,1,1],"target_bbox_norm":[0,0,1,1],"status":"pending"}],"metrics_policy":"diagnostic_only","overall_status":"pending"},
      "review":{"scientific_semantics":"pending","topology":"pending","source_visual_fidelity":"pending","editability":"pending","final_size_render":"pending","independent_review":"not_requested","user_approval":"pending"}
    }


class ReconstructionRecordTests(unittest.TestCase):
    def test_valid_record_reports_full_critical_edge_recall(self):
        result=validate_record(sample_record())
        self.assertEqual(result["critical_edge_recall"],1.0)
        self.assertEqual(result["unmapped_leaf_units"],[])
        self.assertFalse(result["ready_for_release"])

    def test_missing_mapping_is_reported(self):
        record=sample_record()
        record["element_mappings"].pop()
        result=validate_record(record)
        self.assertEqual(result["unmapped_leaf_units"],["node_b"])

    def test_topology_edge_with_unknown_node_fails(self):
        record=sample_record()
        record["topology_graph"]["reconstructed_edges"][0]["target_node_id"]="missing"
        with self.assertRaisesRegex(ReconstructionRecordError,"unknown node"):
            validate_record(record)

    def test_tree_cycle_fails(self):
        record=sample_record()
        record["visual_unit_tree"]["units"][0]["child_ids"]=["panel_a"]
        record["visual_unit_tree"]["units"][1]["child_ids"]=[]
        record["visual_unit_tree"]["units"][2]["parent_id"]="node_b"
        record["visual_unit_tree"]["units"][2]["child_ids"]=["node_b"]
        record["visual_unit_tree"]["units"][3]["parent_id"]="node_a"
        record["visual_unit_tree"]["units"][3]["child_ids"]=["node_a"]
        with self.assertRaisesRegex(ReconstructionRecordError,"cycle detected"):
            validate_record(record)

    def test_require_ready_blocks_unreviewed_render_regions(self):
        with self.assertRaisesRegex(ReconstructionRecordError,"all render regions must be reviewed"):
            validate_record(sample_record(), require_ready=True)

    def test_raster_asset_requires_explicit_editability_boundary(self):
        record=sample_record()
        record["assets"]=[{"id":"logo","source_sha256":"c"*64,"kind":"logo","editability":"raster_asset","attribution":"source"}]
        record["element_mappings"][0]["implementation"]="source_image"
        record["element_mappings"][0]["editability"]="fully_editable"
        record["element_mappings"][0]["source_asset_id"]="logo"
        with self.assertRaisesRegex(ReconstructionRecordError,"must declare raster_asset"):
            validate_record(record)


class VisualDiagnosticTests(unittest.TestCase):
    def test_region_metrics_are_diagnostic_and_range_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            source=Image.new("RGB",(100,100),"white")
            draw=ImageDraw.Draw(source);draw.rectangle((20,20,70,70),outline="black",width=3)
            render=source.copy()
            source.save(root/"source.png");render.save(root/"render.png")
            record=sample_record()
            (root/"record.json").write_text(json.dumps(record),encoding="utf-8")
            result=compare_run(root/"record.json",root/"source.png",root/"render.png",root/"metrics.json")
            metrics=result["regions"][0]["metrics"]
            self.assertEqual(result["overall_status"],"diagnostic_only")
            self.assertLess(metrics["mae"],0.01)
            self.assertGreater(metrics["ssim"],0.99)
            self.assertGreater(metrics["edge_f1"],0.95)
            self.assertTrue((root/"metrics.json").is_file())


if __name__=="__main__":
    unittest.main()
