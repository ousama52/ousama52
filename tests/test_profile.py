import importlib.util
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("stats", ROOT/"scripts"/"update-github-stats.py")
stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stats)

class ProfileTest(unittest.TestCase):
    def test_svg_is_self_contained_and_uses_archive_palette(self):
        palette = {"#101318","#242930","#858F9D","#E4EBF5"}
        for path in ROOT.rglob("*.svg"):
            xml = path.read_text()
            with self.subTest(asset=path.name):
                self.assertIsNotNone(ElementTree.fromstring(xml))
                self.assertTrue(set(re.findall(r"#[\da-fA-F]{6}\b", xml)) <= palette)
                self.assertNotRegex(xml, r"<(?:script|foreignObject)\b|\son\w+=")
                self.assertNotRegex(xml, r"(?:href|src)=['\"]https?://")

    def test_all_readme_images_resolve(self):
        readme = (ROOT/"README.md").read_text()
        images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)",readme)
        self.assertEqual(len(images),10)
        for image in images:
            self.assertTrue((ROOT/image).is_file(), image)

    def test_api_failure_leaves_valid_assets_untouched(self):
        with TemporaryDirectory() as directory:
            assets = Path(directory)
            diagnostic = assets/"system-diagnostics.svg"
            diagnostic.write_text("<svg/>")
            with patch.object(stats,"ASSETS",assets), patch.object(stats,"get",side_effect=HTTPError("",403,"",{},None)), patch.object(sys,"argv",["update"]):
                self.assertEqual(stats.main(),1)
            self.assertEqual(diagnostic.read_text(),"<svg/>")
            self.assertIn("PUBLIC EVENT DATA UNAVAILABLE",(assets/"contribution-matrix.svg").read_text())

if __name__ == "__main__":
    unittest.main()
