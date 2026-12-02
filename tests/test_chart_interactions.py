"""Real-browser checks; accepts an optional deployed URL instead of localhost."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "artifacts/homepage-interactive-charts-20261202"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(url, local):
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1440, "height": 1500}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(url, wait_until="networkidle")
        charts = page.locator(".interactive-chart")
        expect(charts).to_have_count(4, timeout=10000)
        legend = page.locator('.chart-legend button[data-method="7"]')
        legend.scroll_into_view_if_needed()
        page.locator(".results-comparison").screenshot(path=str(OUT / "charts-default.png"))
        legend.hover()
        expect(page.locator('.interactive-chart [data-method="7"].is-muted')).to_have_count(0)
        assert page.locator('.interactive-chart [data-method="5"].is-muted').count() >= 4
        muted = page.locator('.interactive-chart [data-method="5"].is-muted').first
        expect(muted).to_have_css("filter", "grayscale(1)")
        page.locator(".results-comparison").screenshot(path=str(OUT / "charts-highlight.png"))
        expect(muted).to_have_css("filter", "grayscale(1)")
        page.mouse.move(5, 5)
        expect(page.locator(".is-muted")).to_have_count(0)

        # A real point hover selects the same method in both tasks and chart types.
        point = page.locator('[data-chart="wiping-stages"] .chart-hit[data-method="7"][data-stage="2"]')
        point.hover()
        expect(page.locator(".chart-tooltip")).to_contain_text("FWBC-VLA")
        expect(page.locator(".chart-tooltip")).to_contain_text("Wiping: 76%")
        assert page.locator('[data-chart="door-final"] [data-method="5"].is-muted').count() > 0
        page.mouse.move(5, 5)
        expect(page.locator(".chart-tooltip")).to_be_hidden()
        expect(page.locator(".is-muted")).to_have_count(0)

        # Hover the bar and an invisible-height zero bar through its full-column hit area.
        bar = page.locator('[data-chart="door-final"] .chart-hit[data-method="7"]')
        bar.hover()
        expect(page.locator(".chart-tooltip")).to_contain_text("Cross: 52%")
        zero = page.locator('[data-chart="door-final"] .chart-hit[data-method="0"]')
        zero.hover()
        expect(page.locator(".chart-tooltip")).to_contain_text("Cross: 0%")
        page.mouse.move(5, 5)
        legend.focus()
        assert page.locator(".is-muted").count() > 0
        page.keyboard.press("Escape")
        expect(page.locator(".is-muted")).to_have_count(0)

        # Namespacing protects glyph and clip-path references across inline SVGs.
        ids = page.locator("[id]").evaluate_all("els => els.map(el => el.id)")
        assert len(ids) == len(set(ids)), "Duplicate inline SVG IDs"
        assert "best baseline" in page.locator(".improvement-title").inner_text()
        assert "ForceVLA" not in page.locator(".overview-metrics").inner_text()
        expect(page.locator(".gain-arrow")).to_have_count(2)
        for width in (390, 320):
            page.set_viewport_size({"width": width, "height": 844})
            page.wait_for_timeout(150)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"Page overflow at {width}px"
        page.locator(".overview-metrics").screenshot(path=str(OUT / "overview-mobile.png"))
        assert errors == [], errors

        touch = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, reduced_motion="reduce")
        mobile = touch.new_page()
        mobile.goto(url, wait_until="networkidle")
        expect(mobile.locator(".interactive-chart")).to_have_count(4)
        toggle = mobile.locator('.chart-legend button[data-method="7"]')
        toggle.tap()
        expect(toggle).to_have_attribute("aria-pressed", "true")
        assert mobile.locator(".is-muted").count() > 0
        toggle.tap()
        expect(toggle).to_have_attribute("aria-pressed", "false")
        expect(mobile.locator(".is-muted")).to_have_count(0)

        if local:
            fallback = browser.new_page()
            fallback.route("**/assets/charts/*.svg", lambda route: route.abort() if route.request.resource_type == "fetch" else route.continue_())
            fallback.goto(url, wait_until="networkidle")
            expect(fallback.locator(".chart-scroll img")).to_have_count(4)
            for image in fallback.locator(".chart-scroll img").all():
                image.scroll_into_view_if_needed()
            fallback.wait_for_function("[...document.querySelectorAll('.chart-scroll img')].every(el => el.complete && el.naturalWidth > 0)")
            assert fallback.locator(".chart-scroll img").evaluate_all("els => els.every(el => el.complete && el.naturalWidth > 0)")
        browser.close()
    print("PASS: linked hover, tooltip values, zero bars, restore, keyboard, touch, unique SVG IDs, responsive layout" + (", static fallback" if local else " (deployed)"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url")
    args = parser.parse_args()
    if args.url:
        check(args.url, False)
    else:
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            check(f"http://127.0.0.1:{server.server_port}/", True)
        finally:
            server.shutdown()
