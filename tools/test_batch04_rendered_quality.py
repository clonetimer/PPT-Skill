#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches, Pt
from audit_batch04_rendered_quality import edge_stats, pptx_typography


class RenderedQualityTests(unittest.TestCase):
    def test_blank_canvas_cannot_mask_loss_of_detail(self):
        blank = Image.new("RGB", (200, 100), "white")
        detail = blank.copy()
        d = ImageDraw.Draw(detail)
        for x in range(5, 200, 10):
            d.line((x, 0, x, 99), fill="black", width=2)
        a, b = edge_stats(blank, width=200), edge_stats(detail, width=200)
        self.assertEqual(a["edge_percent"], 0)
        self.assertEqual(a["sparse_tile_percent"], 100)
        self.assertGreater(b["edge_percent"], 10)
        self.assertLess(b["sparse_tile_percent"], 10)

    def test_actual_pptx_small_and_unknown_font_runs_are_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.pptx"
            prs = Presentation()
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            p = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(2)).text_frame.paragraphs[0]
            for text, size in [("small", 6.5), ("borderline", 11), ("readable", 14), ("unknown", None)]:
                run = p.add_run()
                run.text = text
                if size is not None:
                    run.font.size = Pt(size)
            prs.save(path)
            report = pptx_typography(path)
            self.assertEqual(report["min_pt"], 6.5)
            self.assertEqual(report["under_10pt"], 1)
            self.assertEqual(report["under_12pt"], 2)
            self.assertEqual(report["unknown_font_runs"][0]["text"], "unknown")


if __name__ == "__main__":
    unittest.main()
