"""Exercise the Method figure with real pointer, keyboard and touch input."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "artifacts/homepage-interactive-method-20261202"


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(url, local):
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1440, "height": 1100}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url, wait_until="networkidle")
        diagram = page.locator("#method-diagram")
        expect(diagram).to_have_class("method-viewer is-enhanced", timeout=10000)
        diagram.scroll_into_view_if_needed()
        diagram.screenshot(path=str(OUT / "method-default.png"))
        history = page.locator('[data-method-id="history-expert"]')
        history.hover()
        expect(diagram).to_have_attribute("data-active", "history-expert")
        expect(page.locator(".method-base")).to_have_css("filter", "grayscale(1)")
        expect(page.locator("#method-description")).to_contain_text("causal torque-and-motion history")
        expect(page.locator('#method-color-mask [data-region="history-expert"]')).to_have_count(1)
        expect(page.locator('#method-color-mask [data-region="history-input"]')).to_have_count(1)
        expect(page.locator('#method-color-mask [data-region="compensator"]')).to_have_count(0)
        diagram.screenshot(path=str(OUT / "method-history.png"))

        edge = page.locator('[data-method-id="descriptor-to-vla"]')
        # Horizontal SVG paths have a zero-height geometry box, although their
        # stroke is visible and receives pointer events. Move onto the stroke.
        point = edge.locator("path").evaluate("el => { const p = el.getPointAtLength(el.getTotalLength()/2).matrixTransform(el.getScreenCTM()); return {x:p.x,y:p.y}; }")
        page.mouse.move(point['x'], point['y'])
        expect(diagram).to_have_attribute("data-active", "descriptor-to-vla")
        expect(page.locator("#method-description")).to_contain_text("13")
        for node in ("contact-history", "normalization", "descriptor-to-vla"):
            expect(page.locator(f'#method-color-mask [data-region="{node}"]')).to_have_count(1)
        diagram.screenshot(path=str(OUT / "method-arrow.png"))
        page.mouse.move(5, 5)
        expect(diagram).to_have_attribute("data-active", "")
        expect(page.locator(".method-base")).to_have_css("filter", "none")

        # Keyboard exposes the same explanation and resets without a mouse.
        gate = page.locator('[data-method-id="fixed-gate"]')
        gate.focus()
        expect(page.locator("#method-description")).to_contain_text("blends")
        page.keyboard.press("Escape")
        expect(diagram).to_have_attribute("data-active", "")
        page.keyboard.press("Enter")
        expect(gate).to_have_attribute("aria-pressed", "true")
        page.keyboard.press("Enter")
        expect(gate).to_have_attribute("aria-pressed", "false")

        # Every keyboard-reachable item has a valid explanation and mask region.
        ids = page.locator(".method-hit").evaluate_all("els => els.map(el => el.dataset.methodId)")
        assert len(ids) >= 25 and len(ids) == len(set(ids))
        for item in ids:
            page.locator(f'[data-method-id="{item}"]').focus()
            expect(diagram).to_have_attribute("data-active", item)
            assert page.locator("#method-description").inner_text().strip()
            assert page.locator("#method-color-mask [data-region]").count() > 0
        page.keyboard.press("Escape")
        for width in (390, 320):
            page.set_viewport_size({"width": width, "height": 844})
            page.wait_for_timeout(150)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert errors == [], errors

        mobile_context = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, reduced_motion="reduce")
        mobile = mobile_context.new_page()
        mobile.goto(url, wait_until="networkidle")
        mobile_diagram = mobile.locator("#method-diagram")
        expect(mobile_diagram).to_have_class("method-viewer is-enhanced")
        node = mobile.locator('[data-method-id="compensator"]')
        node.tap()
        expect(node).to_have_attribute("aria-pressed", "true")
        expect(mobile.locator("#method-description")).to_contain_text("projected body load")
        mobile_diagram.screenshot(path=str(OUT / "method-mobile.png"))
        node.tap()
        expect(mobile_diagram).to_have_attribute("data-active", "")

        if local:
            fallback = browser.new_page(viewport={"width": 390, "height": 844})
            fallback.route("**/assets/method-diagram.json", lambda r: r.abort())
            fallback.goto(url, wait_until="networkidle")
            base = fallback.locator(".method-base")
            base.scroll_into_view_if_needed()
            fallback.wait_for_function("document.querySelector('.method-base').complete")
            assert base.evaluate("el => el.naturalWidth === 3000")
            expect(fallback.locator(".method-hit")).to_have_count(0)
            assert fallback.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()
    print("PASS: Method module/arrow highlight, endpoint and signal masks, reset, descriptions, keyboard, touch, responsive layout" + (", static fallback" if local else " (deployed)"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url")
    args = parser.parse_args()
    if args.url:
        check(args.url, False)
    else:
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            check(f"http://127.0.0.1:{server.server_port}/", True)
        finally:
            server.shutdown()
