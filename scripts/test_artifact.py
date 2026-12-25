"""Run after the demo build. All negative cases use a scratch copy."""

import shutil
import tempfile
import unittest
from pathlib import Path

import artifact


class ArtifactTest(unittest.TestCase):
    def test_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            shutil.copytree("frontend/dist-demo", site)
            expected = artifact.files(site)
            extra = site / "extra.map"
            extra.write_text("fictional")
            with self.assertRaises(ValueError):
                artifact.files(site)
            extra.unlink()
            extra.symlink_to(site / "index.html")
            with self.assertRaises(ValueError):
                artifact.files(site)
            extra.unlink()
            html = site / "index.html"
            html.write_text(html.read_text() + " ")
            with self.assertRaises(ValueError):
                artifact.verify_files(site, expected)
            html.write_text("http://127.0.0.1:8000/api/v1")
            with self.assertRaises(ValueError):
                artifact.files(site)
