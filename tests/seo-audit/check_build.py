"""Read-only validation of built HTML, PNG headers and ZIP payload."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, urljoin
import xml.etree.ElementTree as ET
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
        self.link_tags = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "meta":
            self.meta[d.get("property", d.get("name"))] = d.get("content")
        if tag == "link":
            self.link_tags.append(d)
        if tag == "a":
            self.links.append(d.get("href", ""))

class BuildChecks(unittest.TestCase):
    def test_canonical_contract(self):
        origin = "https://ahmadrastibarzoki.ir"
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
        sitemap = ET.parse(ROOT / "sitemap.xml")
        records = sitemap.findall("s:url", ns)
        locations = {r.findtext("s:loc", namespaces=ns) for r in records}
        self.assertEqual(len(locations), len(records))
        for record in records:
            loc = record.findtext("s:loc", namespaces=ns)
            self.assertTrue(loc.startswith(origin + "/") and loc.endswith("/"), loc)
            path = ROOT / urlparse(loc).path.lstrip("/") / "index.html"
            self.assertTrue(path.is_file(), loc)
            page = Page(path)
            canonical = [l.get("href") for l in page.link_tags if l.get("rel") == "canonical"]
            self.assertEqual(canonical, [loc], loc)
            self.assertEqual(page.meta.get("og:url"), loc, loc)
            html_alts = {l["hreflang"]: l["href"] for l in page.link_tags if l.get("rel") == "alternate" and "hreflang" in l}
            xml_alts = {l.get("hreflang"): l.get("href") for l in record.findall("x:link", ns)}
            self.assertEqual(html_alts, xml_alts, loc)
            for alt in html_alts.values():
                self.assertIn(alt, locations)
            self.assertNotIn("noindex", (page.meta.get("robots") or "").lower())
        for file in ROOT.rglob("index.html"):
            page = Page(file)
            relative = file.parent.relative_to(ROOT).as_posix()
            expected = origin + ("/" if relative == "." else "/" + relative + "/")
            self.assertEqual([l.get("href") for l in page.link_tags if l.get("rel") == "canonical"], [expected], str(file))
            for href in page.links:
                target = urlparse(urljoin(expected, href))
                if target.netloc != urlparse(origin).netloc:
                    continue
                route = target.path.rstrip("/")
                if (ROOT / route.lstrip("/") / "index.html").is_file():
                    self.assertTrue(target.path.endswith("/"), f"{file}: {href}")
        for prefix in ("", "fa/"):
            feed = ET.parse(ROOT / prefix / "rss.xml")
            self.assertEqual(feed.findtext("channel/link"), origin + "/" + prefix + "insights/")
            for item in feed.findall("channel/item"):
                link, guid = item.findtext("link"), item.findtext("guid")
                self.assertIn(link, locations)
                self.assertTrue(link.endswith("/"))
                self.assertEqual(guid, link.rstrip("/"), "RSS GUID must retain its pre-migration value")
    def test_ai_automation_cluster(self):
        # Required editorial links, rather than a synthetic all-to-all mesh.
        slugs = {
            "hub": "from-ai-prototype-to-usable-product",
            "portal": "ai-task-management-portal-mcp-approval-gates",
            "kit": "chathandoffkit-persistent-ai-project-memory",
            "memory": "portable-ai-project-memory-checkpoint-resume-guide",
            "hitl": "human-in-the-loop-ai-workflows-approval-audit-failure-recovery",
            "n8n": "n8n-ai-workflow-webhook-validated-output",
            "data": "practical-data-validation-ai-ready-pipelines",
        }
        required = {
            "hub": {"portal", "kit", "memory", "hitl", "n8n", "data"},
            "portal": {"hub", "n8n", "hitl"},
            "kit": {"hub", "memory"},
            "memory": {"hub", "kit", "hitl"},
            "hitl": {"hub", "portal", "data", "n8n", "memory"},
            "n8n": {"hub", "portal", "data", "hitl"},
            "data": {"hub", "n8n", "hitl"},
        }
        for locale in ("", "fa/"):
            base = "/" + locale + "insights/"
            titles = set()
            count = 0
            for key, slug in slugs.items():
                with self.subTest(locale=locale, article=slug):
                    route = base + slug + "/"
                    file = ROOT / route.lstrip("/") / "index.html"
                    self.assertTrue(file.is_file(), route)
                    page = Page(file)
                    canonical = "https://ahmadrastibarzoki.ir" + route
                    self.assertEqual(page.meta.get("og:url"), canonical)
                    title = page.meta.get("og:title")
                    self.assertTrue(title, route)
                    self.assertNotIn(title, titles, route)
                    titles.add(title)
                    self.assertTrue(page.meta.get("description"), route)
                    for target in required[key]:
                        href = base + slugs[target] + "/"
                        self.assertIn(href, page.links, f"{route} -> {href}")
                        self.assertTrue((ROOT / href.lstrip("/") / "index.html").is_file(), href)
                        count += 1
                    # Cluster links must preserve the reader's language.
                    other_base = "/insights/" if locale else "/fa/insights/"
                    for target_slug in slugs.values():
                        self.assertNotIn(other_base + target_slug + "/", page.links if target_slug != slug else [], route)
            print(f"AI automation cluster {locale or 'en/'}: {len(titles)} pages; {count} required directed links")
    def test_openhire_portfolio(self):
        repository = "https://github.com/ahmadrastibarzoki/openhire-recruitment-platform"
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        for prefix in ("", "fa/"):
            route = "/" + prefix + "projects/openhire/"
            file = ROOT / route.lstrip("/") / "index.html"
            page = Page(file)
            listing = Page(ROOT / prefix / "projects/index.html")
            self.assertIn(route, listing.links)
            self.assertIn("https://ahmadrastibarzoki.ir" + route, sitemap)
            self.assertEqual(page.meta["og:image"], "https://ahmadrastibarzoki.ir/og/openhire-architecture.png")
            for i in range(1, 6):
                self.assertIn(repository + f"/releases/tag/v{i}.0.0", page.links)
            self.assertIn(repository + "/blob/v5.0.0/README.md#rest-endpoints", page.links)
            self.assertIn(repository + "/actions/runs/47654091010", page.links)
            text = file.read_text(encoding="utf-8")
            self.assertIn('sandbox="allow-scripts"', text)
            self.assertIn('srcdoc=', text)
            self.assertNotIn('sandbox="allow-scripts allow-same-origin"', text)
            self.assertIn("SoftwareSourceCode", text)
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

    def test_ollama_bilingual_guide(self):
        slug = "ollama-local-model-context-memory"
        origin = "https://ahmadrastibarzoki.ir"
        related = ["from-ai-prototype-to-usable-product", "n8n-ai-workflow-webhook-validated-output", "practical-data-validation-ai-ready-pipelines"]
        for prefix in ("", "fa/"):
            route = "/" + prefix + "insights/" + slug + "/"
            file = ROOT / route.lstrip("/") / "index.html"
            page = Page(file)
            html = file.read_text(encoding="utf-8")
            self.assertEqual(page.meta["og:url"], origin + route)
            self.assertEqual(page.meta["og:image"], origin + "/og/ollama-local-memory.png")
            self.assertIn("BlogPosting", html)
            self.assertIn("BreadcrumbList", html)
            self.assertIn("context_length", html)
            self.assertIn("keep_alive", html)
            self.assertIn("https://docs.ollama.com/api/ps", page.links)
            self.assertIn(origin + route, (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
            self.assertIn(origin + route, (ROOT / prefix / "rss.xml").read_text(encoding="utf-8"))
            alts = {x["hreflang"]: x["href"] for x in page.link_tags if "hreflang" in x}
            self.assertEqual(alts, {"en": origin + "/insights/" + slug + "/", "fa": origin + "/fa/insights/" + slug + "/", "x-default": origin + "/insights/" + slug + "/"})
            for target in related:
                href = "/" + prefix + "insights/" + target + "/"
                self.assertIn(href, page.links)
                self.assertIn(route, Page(ROOT / href.lstrip("/") / "index.html").links)

    def test_december_integration_lab(self):
        origin = "https://ahmadrastibarzoki.ir"
        pairs = [["mcp-vs-api-vs-webhook","mcp-api-webhook-integration"],["rag-business-rules-n8n","rag-business-rules"],["ai-agent-testing-checklist","ai-agent-testing"]]
        for prefix in ("", "fa/"):
            for slug, image in pairs:
                route = "/" + prefix + "insights/" + slug + "/"
                page = Page(ROOT / route.lstrip("/") / "index.html")
                self.assertEqual(page.meta["og:url"], origin + route)
                self.assertEqual(page.meta["og:image"], origin + "/og/" + image + ".png")
                self.assertIn("/downloads/ai-integration-lab/fixture.py", page.links)
                self.assertIn(origin + route, (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
                self.assertIn(origin + route, (ROOT / prefix / "rss.xml").read_text(encoding="utf-8"))
                alts = {x["hreflang"]: x["href"] for x in page.link_tags if "hreflang" in x}
                self.assertEqual(alts["en"], origin + "/insights/" + slug + "/")
                self.assertEqual(alts["fa"], origin + "/fa/insights/" + slug + "/")
        self.assertEqual((ROOT / "downloads/ai-integration-lab/fixture.py").read_bytes(),
                         Path("public/downloads/ai-integration-lab/fixture.py").read_bytes())

    def test_december_editorial_dates_preserve_actual_publication(self):
        dates = {"mcp-vs-api-vs-webhook": "2026-12-18", "rag-business-rules-n8n": "2026-12-23", "ai-agent-testing-checklist": "2026-12-28"}
        actual = "2026-12-28T00:00:00.000Z"
        for prefix in ("", "fa/"):
            feed = ET.parse(ROOT / prefix / "rss.xml")
            items = {x.findtext("link"): x.findtext("pubDate") for x in feed.findall("channel/item")}
            for slug, editorial in dates.items():
                route = "/" + prefix + "insights/" + slug + "/"
                file = ROOT / route.lstrip("/") / "index.html"
                html = file.read_text(encoding="utf-8")
                self.assertEqual(Page(file).meta["article:published_time"], actual)
                self.assertIn('datetime="' + actual + '"', html)
                self.assertIn("28 Dec 2026", items["https://ahmadrastibarzoki.ir" + route])
                if editorial != "2026-12-28":
                    self.assertIn('datetime="' + editorial + 'T00:00:00.000Z"', html)
                    self.assertIn('data-date-kind="editorial"', html)
            archive = (ROOT / prefix / "insights" / "index.html").read_text(encoding="utf-8")
            self.assertIn('datetime="2026-12-18T00:00:00.000Z"', archive)
            self.assertIn('datetime="2026-12-23T00:00:00.000Z"', archive)

if __name__ == "__main__":
    unittest.main(verbosity=2)
