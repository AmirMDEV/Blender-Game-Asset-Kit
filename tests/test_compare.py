"""Offline comparator regressions using disposable, synthetic PNGs."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import compare


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name)
        cls.reference = cls.root / "reference"
        cls.reference.mkdir()
        y, x = np.indices((768, 960), dtype=np.uint16)
        cls.base = np.stack((45 + x % 100, 60 + y % 140,
                             52 + 125 * ((x // 5 + y // 8) % 2)), axis=2).astype(np.uint8)
        for i, name in enumerate(compare.BOXES):
            Image.fromarray(cls.base + i).save(cls.reference / f"{name}.png")

    def setUp(self):
        self.work = self.root / self._testMethodName
        self.candidate = self.work / "candidate"
        self.candidate.mkdir(parents=True)
        self.output = self.work / "report"
        for i, name in enumerate(compare.BOXES):
            Image.fromarray(self.base + i + 1).save(self.candidate / f"{name}.png")

    def run_cli(self, *extra):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = compare.main([str(self.reference), str(self.candidate),
                                     str(self.output), *extra])
            except SystemExit as exc:
                code = exc.code
        if code == 2:
            return code, err.getvalue()
        report = json.loads((self.output / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(out.getvalue()), {k: v for k, v in report.items() if k != "views"})
        return code, report

    def test_small_colour_change_writes_offline_report_and_preserves_run(self):
        code, result = self.run_cli()
        self.assertEqual(code, 0)
        self.assertTrue(result["passed"])
        self.assertEqual(result["identical_views"], [])
        self.assertEqual(result["comparison_size"], [960, 768])
        self.assertEqual(result["thresholds"], {"mean": 95, "view": 93, "region": 87})
        self.assertEqual(list(result["views"]), ["Hero", "Handle", "Controls", "Grazing"])
        self.assertEqual(sum(len(v["regions"]) for v in result["views"].values()), 26)
        self.assertEqual(result["views"]["Hero"]["rgb_mae"], 1.0)
        self.assertGreater(result["mean_score"], 99)
        html = (self.output / "index.html").read_text(encoding="utf-8")
        self.assertEqual(html.count("data:image/png;base64,"), 8)
        self.assertNotIn("://", html)
        self.assertNotIn(str(self.work), html)
        self.assertIn("C1 scratches", html)
        self.assertIn("default-src 'none'", html)
        code, error = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("already exists", error)
        self.assertEqual((self.output / "index.html").read_text(encoding="utf-8"), html)

    def test_exact_copy_and_reencoded_copy_need_explicit_calibration_flag(self):
        (self.candidate / "Hero.png").write_bytes((self.reference / "Hero.png").read_bytes())
        Image.fromarray(self.base + 1).convert("RGBA").save(self.candidate / "Handle.png")
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        self.assertTrue(result["similarity_pass"])
        self.assertFalse(result["passed"])
        self.assertEqual(result["identical_views"], ["Hero", "Handle"])
        self.assertTrue(result["views"]["Hero"]["byte_identical"])
        self.assertFalse(result["views"]["Handle"]["byte_identical"])
        self.assertTrue(result["views"]["Handle"]["pixel_identical"])
        self.output = self.work / "calibration"
        code, result = self.run_cli("--allow-identical")
        self.assertEqual(code, 0)
        self.assertTrue(result["allow_identical"])
        self.assertEqual(result["identical_views"], ["Hero", "Handle"])

    def test_missing_inputs_and_invalid_png_do_not_create_reports(self):
        path = self.candidate / "Hero.png"
        path.unlink()
        code, error = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("Hero.png", error)
        self.assertFalse(self.output.exists())
        for invalid in (Image.new("RGB", (480, 384)), Image.new("RGB", (960, 720)),
                        Image.new("RGBA", (960, 768)), Image.new("L", (960, 768)), None):
            with self.subTest(invalid=invalid):
                if invalid is None:
                    path.write_bytes(b"invalid")
                else:
                    invalid.save(path)
                code, _ = self.run_cli()
                self.assertEqual(code, 2)
                self.assertFalse(self.output.exists())

    def test_local_defect_fails_even_with_passing_camera_scores(self):
        target = self.base + 3
        x0, y0, x1, y1 = compare.BOXES["Controls"][1]["Foot wear"]
        target[y0:y1, x0:x1] = 0
        Image.fromarray(target).save(self.candidate / "Controls.png")
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        self.assertFalse(result["similarity_pass"])
        self.assertGreater(result["mean_score"], 95)
        self.assertGreater(result["min_view_score"], 93)
        self.assertFalse(result["views"]["Controls"]["regions"]["Foot wear"]["passed"])

    def test_global_colour_bias_fails_mean(self):
        for i, name in enumerate(compare.BOXES):
            Image.fromarray(self.base + i + 8).save(self.candidate / f"{name}.png")
        report, _ = compare.evaluate(self.reference, self.candidate)
        self.assertGreater(report["min_view_score"], 93)
        self.assertLess(report["mean_score"], 95)
        self.assertFalse(report["passed"])

    def test_one_shifted_camera_fails(self):
        shifted = np.roll(self.base, 3, axis=1)
        Image.fromarray(shifted).save(self.candidate / "Hero.png")
        report, _ = compare.evaluate(self.reference, self.candidate, allow_identical=True)
        self.assertLess(report["views"]["Hero"]["score"], 93)
        self.assertFalse(report["passed"])

    def test_matching_registered_widths_and_fixed_boxes(self):
        Image.new("RGB", (1150, 920), "gray").save(self.candidate / "Hero.png")
        frame, meta = compare.read_frame(self.candidate / "Hero.png")
        self.assertEqual(meta["size"], [1150, 920])
        self.assertEqual(frame.shape, (768, 960, 3))
        for crop, regions in compare.BOXES.values():
            x0, y0, x1, y1 = crop
            self.assertTrue(0 <= x0 < x1 <= 960 and 0 <= y0 < y1 <= 768)
            for a, b, c, d in regions.values():
                self.assertTrue(x0 <= a < c <= x1 and y0 <= b < d <= y1)
            outside = self.base.copy()
            outside[:y0] = 0
            self.assertEqual(compare.measure(self.base, outside, crop, 93)["score"], 100)


if __name__ == "__main__":
    unittest.main()
