from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import unittest

from exercise import prepare


class HandOff(unittest.TestCase):
    def test_two_artists(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = prepare("independent", root / "a")["sha256"]
            b = prepare("guided", root / "b")["sha256"]
            for name in a:
                if name != "docs/INDEPENDENT.md":
                    self.assertEqual(a[name], b[name])
            self.assertNotIn("tools/assembly.py", a)
            self.assertNotIn("kit.py", a)
            self.assertIn("tools/assembly.py", b)
            self.assertIn("kit.py", b)
            self.assertNotIn("samples/field.py", b)
            for key, digest in b.items():
                self.assertTrue(key.endswith((".md",".json",".html",".js",".py",".txt")) or
                                key.startswith("reference/") and key.endswith(".png"))
                self.assertEqual(hashlib.sha256((root / "b" / key).read_bytes()).hexdigest(), digest)
            with self.assertRaises(FileExistsError):
                prepare("guided", root / "a")
