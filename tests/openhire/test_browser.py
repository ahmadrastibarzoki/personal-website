"""Browser acceptance for the isolated OpenHire portfolio simulation (no real backend)."""
import re
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import hashlib
import base64

ORIGIN = "http://127.0.0.1:8768"
ROUTES = ["/projects/openhire/", "/fa/projects/openhire/"]
OUT = Path("openhire-preview-evidence")

class OpenHireBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()
        OUT.mkdir(exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def test_interactions_and_isolation(self):
        for route in ROUTES:
            for viewport in ({"width": 390, "height": 844}, {"width": 1440, "height": 1000}):
                with self.subTest(route=route, viewport=viewport):
                    context = self.browser.new_context(viewport=viewport, color_scheme="light")
                    try:
                        requests = []
                        external = []
                        def intercept(req):
                            if req.request.url.startswith(ORIGIN + "/"):
                                req.continue_()
                            else:
                                external.append(req.request.url)
                                req.abort()
                        context.route("**/*", intercept)
                        page = context.new_page()
                        errors = []
                        page.on("pageerror", lambda e: errors.append(str(e)))
                        page.goto(ORIGIN + route)
                        frame_el = page.locator("#openhire-demo-frame")
                        expect(frame_el).to_have_attribute("sandbox", "allow-scripts")
                        frame_el.scroll_into_view_if_needed()
                        frame = frame_el.content_frame
                        expect(frame.locator("#name")).to_have_value("Candidate 06")
                        expect(frame.locator("#email")).to_have_value("candidate6@example.test")
                        self.assertTrue(frame.locator("#name").get_attribute("readonly") is not None)
                        self.assertTrue(frame.locator("#email").get_attribute("readonly") is not None)
                        html = frame_el.get_attribute("srcdoc")
                        script = re.search(r"<script>([\s\S]*?)</script>", html).group(1)
                        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
                        self.assertIn("script-src 'sha256-" + digest + "'", html)
                        self.assertIn("connect-src 'none'", html)
                        self.assertIn("form-action 'none'", html)
                        self.assertEqual(frame.locator("form").count(), 0)
                        page.on("request", lambda r: requests.append((r.url, r.method)))
                        isolation = frame.locator("body").evaluate("""async () => {
                            const result = {};
                            try { void parent.document; result.parentBlocked = false; } catch { result.parentBlocked = true; }
                            try { void localStorage.length; result.storageBlocked = false; } catch { result.storageBlocked = true; }
                            try { void navigator.serviceWorker; result.workerBlocked = false; } catch { result.workerBlocked = true; }
                            try { await fetch('http://127.0.0.1:8768/openhire-network-probe'); result.fetchBlocked = false; } catch { result.fetchBlocked = true; }
                            return result;
                        }""")
                        self.assertEqual(isolation, {"parentBlocked": True, "storageBlocked": True, "workerBlocked": True, "fetchBlocked": True})
                        frame.locator("#submit").click()
                        expect(frame.locator("#message")).not_to_have_text("")
                        frame.locator("#job").select_option("software-engineer")
                        frame.locator("#consent").check()
                        frame.locator("#submit").click()
                        expect(frame.locator("#message")).to_contain_text("DEMO-006")
                        expect(frame.locator("#name")).to_have_value("Candidate 07")
                        frame.locator("#admin-tab").click()
                        expect(frame.locator("#login")).to_be_visible()
                        expect(frame.locator("#dashboard")).to_be_hidden()
                        frame.locator("#enter").click()
                        expect(frame.locator(".record")).to_have_count(6)
                        frame.locator("#filter").select_option("new")
                        expect(frame.locator(".record")).to_have_count(2)
                        frame.locator("#query").fill("candidate6@example.test")
                        expect(frame.locator(".record")).to_have_count(1)
                        row = frame.locator('[data-record="DEMO-006"]')
                        row.locator("select").select_option("interview")
                        row.locator("button").click()
                        expect(frame.locator(".record")).to_have_count(0)
                        frame.locator("#filter").select_option("interview")
                        expect(row).to_be_visible()
                        expect(row.locator("select")).to_have_value("interview")
                        frame.locator("#query").fill("<img src=x onerror=alert(1)>")
                        expect(frame.locator(".record")).to_have_count(0)
                        frame.locator("#query").fill("")
                        frame.locator("#filter").select_option("")
                        expect(frame.locator(".record")).to_have_count(6)
                        frame.locator("#theme").click()
                        expect(frame.locator("html")).to_have_attribute("data-theme","dark")
                        self.assertTrue(frame.locator("body").evaluate("() => document.documentElement.scrollWidth <= innerWidth + 1"))
                        self.assertTrue(page.locator("body").evaluate("() => document.documentElement.scrollWidth <= innerWidth + 1"))
                        locale = "fa" if route.startswith("/fa") else "en"
                        page.screenshot(path=str(OUT / f"{locale}-{viewport['width']}-admin.png"), full_page=False)
                        frame.locator("#logout").click()
                        expect(frame.locator("#dashboard")).to_be_hidden()
                        frame.locator("#enter").click()
                        expect(frame.locator(".record")).to_have_count(6)
                        frame.locator("#reset").click()
                        expect(frame.locator("#careers")).to_be_visible()
                        expect(frame.locator("#name")).to_have_value("Candidate 06")
                        frame.locator("#admin-tab").click()
                        expect(frame.locator("#login")).to_be_visible()
                        frame.locator("#enter").click()
                        expect(frame.locator(".record")).to_have_count(5)
                        frame.locator("#careers-tab").click()
                        frame.locator("#consent").check()
                        frame.locator("#submit").click()
                        expect(frame.locator("#name")).to_have_value("Candidate 07")
                        page.reload()
                        page.locator("#openhire-demo-frame").scroll_into_view_if_needed()
                        expect(page.frame_locator("#openhire-demo-frame").locator("#name")).to_have_value("Candidate 06")
                        self.assertFalse(any("openhire-network-probe" in u or method in ("POST", "PATCH", "PUT", "DELETE") for u, method in requests), requests)
                        self.assertEqual(errors, [], errors)
                        print(f"PASS {locale} {viewport['width']}px: submit, login, search/filter, update, theme, logout, reset, reload, sandbox/CSP")
                    finally:
                        context.close()

    def test_separate_instances(self):
        context = self.browser.new_context()
        try:
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(ORIGIN + "/") else route.abort())
            a = context.new_page()
            b = context.new_page()
            for page in (a,b):
                page.goto(ORIGIN + ROUTES[0])
                page.locator("#openhire-demo-frame").scroll_into_view_if_needed()
            fa, fb = [p.frame_locator("#openhire-demo-frame") for p in (a,b)]
            fa.locator("#consent").check()
            fa.locator("#submit").click()
            expect(fa.locator("#name")).to_have_value("Candidate 07")
            expect(fb.locator("#name")).to_have_value("Candidate 06")
            for f in (fa,fb):
                f.locator("#admin-tab").click()
                f.locator("#enter").click()
            expect(fa.locator(".record")).to_have_count(6)
            expect(fb.locator(".record")).to_have_count(5)
        finally:
            context.close()

if __name__ == "__main__":
    unittest.main(verbosity=2)
