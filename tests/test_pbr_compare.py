"""Foreground, registration and normal-only control regressions. No GPU required."""
import io
import json
from pathlib import Path
import struct
import sys
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pbr_compare as pbr


def fixture(normal, geometry=b"mesh", color=b"base"):
    """Minimal GLB layout for the embedded texture isolation check."""
    png = io.BytesIO()
    Image.new("RGB", (2, 2), normal).save(png, "PNG")
    data, views = bytearray(), []
    for chunk in (geometry, png.getvalue(), color):
        views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(chunk)))
        data.extend(chunk)
        data.extend(b"\0" * (-len(data) % 4))
    doc = dict(buffers=[dict(byteLength=len(data))], bufferViews=views,
               materials=[dict(normalTexture=dict(index=0))],
               textures=[dict(source=0)], images=[dict(bufferView=1)])
    header = json.dumps(doc).encode()
    header += b" " * (-len(header) % 4)
    return (struct.pack("<4sIII4s", b"glTF", 2, 28+len(data)+len(header), len(header), b"JSON")
            + header + struct.pack("<I4s", len(data), b"BIN\0") + data)


class PBRComparisonTests(unittest.TestCase):
    def setUp(self):
        self.frame = np.zeros((64, 64, 4), np.uint8)
        self.frame[24:40, 24:40] = (103, 116, 95, 255)

    def test_background_never_contributes_even_at_silhouette(self):
        other = self.frame.copy()
        other[other[..., 3] == 0, :3] = 255
        result = pbr.measure(self.frame, other)
        self.assertEqual(result["foreground_pixels"], 256)
        self.assertEqual(result["ssim"], 1)
        self.assertEqual(result["rgb_mae"], 0)
        other[24:40, 24:40, :3] += 20
        result = pbr.measure(self.frame, other)
        self.assertEqual(result["rgb_mae"], 20)
        self.assertEqual(result["pixels_over_8_pct"], 100)
        self.assertLess(result["ssim"], 1)

    def test_silhouette_loss_fails_even_with_identical_shared_pixels(self):
        other = self.frame.copy()
        other[32:] = 0
        row, = pbr.compare(dict(original=[self.frame], optimized=[other]), [dict(kind="whole")])
        self.assertFalse(row["passed"])
        self.assertEqual(row["original_vs_optimized"]["silhouette_iou"], .5)
        self.assertEqual(row["original_vs_optimized"]["ssim"], 1)

    def test_no_shared_pixels(self):
        with self.assertRaisesRegex(ValueError, "No common foreground"):
            pbr.measure(self.frame, np.roll(self.frame, 32, axis=1))

    def test_diagnostic_control_distinguishes_missing_ridges(self):
        ridged = self.frame.copy()
        ridged[24:40:2, 24:40, :3] += 30
        cameras = [dict(kind="macro")]
        row, = pbr.compare(dict(original=[ridged], optimized=[ridged], flat=[self.frame]), cameras)
        self.assertTrue(row["passed"])
        self.assertLess(row["original_vs_flat"]["ssim"], .5)
        self.assertEqual(row["optimized_vs_flat"]["rgb_mae"], 15)
        failed, = pbr.compare(dict(original=[ridged], optimized=[self.frame]), cameras)
        self.assertFalse(failed["passed"])

    def test_reject_changes_beyond_flat_normals(self):
        source, flat = fixture((151, 125, 253)), (128, 128, 255)
        self.assertEqual(pbr.validate_control(source, fixture(flat))["neutralised_texels"], 4)
        for invalid in (source, fixture((151, 100, 253)), fixture(flat, geometry=b"oops"),
                        fixture(flat, color=b"blue")):
            with self.assertRaises(ValueError):
                pbr.validate_control(source, invalid)
