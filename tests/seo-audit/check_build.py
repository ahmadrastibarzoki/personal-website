"""Read-only validation of built HTML, PNG headers and ZIP payload."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
import json
import struct
import unittest
import zipfile

ROOT = Path("dist")
SOURCE = Path("public/downloads/n8n-ai-workflow")
SLUG = "n8n-ai-workflow-webhook-validated-output"
FILES = {"workflow.json", "mock_model.py", "acceptance.py", "README.txt"}
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.meta = {}
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "meta":
            self.meta[d.get("property", d.get("name"))] = d.get("content")
        if tag == "a":
            self.links.append(d.get("href", ""))

class BuildChecks(unittest.TestCase):
    def test_identity(self):
        for file in ROOT.rglob("*.html"):
            text = file.read_text(encoding="utf-8")
            self.assertNotIn("ahmadrasti75", text.lower(), str(file))
        for path in ["contact/index.html","fa/contact/index.html"]:
            page = Page(ROOT / path)
            self.assertIn("https://x.com/AhmadRastiB", page.links)
            self.assertEqual(page.meta["twitter:creator"], "@AhmadRastiB")
    def test_zip_bytes(self):
        path = ROOT / "downloads/n8n-ai-workflow/n8n-ai-workflow.zip"
        with zipfile.ZipFile(path) as archive:
            self.assertEqual(set(archive.namelist()), FILES)
            self.assertEqual(len(archive.namelist()), 4)
            self.assertIsNone(archive.testzip())
            for file in FILES:
                self.assertEqual(archive.read(file), (SOURCE / file).read_bytes())
                self.assertEqual((path.parent / file).read_bytes(), (SOURCE / file).read_bytes())
    def test_bilingual_links(self):
        for prefix in ["", "fa/"]:
            page = Page(ROOT / (prefix + "insights/" + SLUG + "/index.html"))
            self.assertIn("/downloads/n8n-ai-workflow/n8n-ai-workflow.zip", page.links)
            self.assertIn("/downloads/n8n-ai-workflow/workflow.json", page.links)
            self.assertIn("https://github.com/ahmadrastibarzoki/personal-website/tree/main/public/downloads/n8n-ai-workflow", page.links)
            for name in ["mock_model.py", "acceptance.py"]:
                self.assertIn("https://github.com/ahmadrastibarzoki/personal-website/blob/main/public/downloads/n8n-ai-workflow/" + name, page.links)
    def test_raster_dimensions_and_coverage(self):
        diagrams = list(Path("public/images").glob("*.svg"))
        self.assertGreater(len(diagrams), 0)
        for diagram in diagrams:
            png = ROOT / "og" / (diagram.stem + ".png")
            data = png.read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", data[16:24]), (1200,630))
            self.assertEqual((ROOT / "images" / diagram.name).read_bytes(), diagram.read_bytes())
        count = 0
        for file in ROOT.rglob("*.html"):
            page = Page(file)
            og = page.meta.get("og:image")
            if og:
                self.assertFalse(og.endswith(".svg"), str(file))
                self.assertEqual(page.meta.get("twitter:image"), og, str(file))
                url = urlparse(og)
                if url.netloc == "ahmadrastibarzoki.ir":
                    self.assertTrue((ROOT / url.path.lstrip("/")).is_file(), og)
                if url.path.startswith("/og/"):
                    count += 1
        self.assertGreaterEqual(count, 18)
        print(f"Verified {len(diagrams)} raster files; {count} HTML pages reference raster share cards")

if __name__ == "__main__":
    unittest.main(verbosity=2)
