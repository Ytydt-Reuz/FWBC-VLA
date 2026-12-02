"""Check fixed Method instructions and the three-panel paradigm comparison."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import argparse
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / 'artifacts/homepage-trim-caption-20261202'

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

def check(url):
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        page = browser.new_page(viewport={'width':1440,'height':1200}, reduced_motion='reduce')
        errors=[]
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url, wait_until='networkidle')
        expect(page.locator('#method-title')).to_have_text('Framework')
        page.evaluate('document.fonts.ready')
        for width in (1440,1280):
            page.set_viewport_size({'width':width,'height':1200})
            for selector in ('#method > .lede','#results > .lede','.whole-body-lede'):
                assert page.locator(selector).evaluate('el=>el.clientHeight <= parseFloat(getComputedStyle(el).lineHeight)+1'), (width,selector)
        page.set_viewport_size({'width':1440,'height':1200})
        expect(page.locator('#method-diagram')).to_have_class('method-viewer is-enhanced')
        page.locator('#method-diagram').scroll_into_view_if_needed()
        page.wait_for_load_state('networkidle')
        page.evaluate('document.fonts.ready')
        hint=page.locator('.method-hint')
        assert hint.evaluate("el => !el.closest('.method-note')")
        y=hint.evaluate('el=>el.getBoundingClientRect().top + scrollY')
        assert page.locator('#method-selection-title').evaluate('el=>el.getBoundingClientRect().width') >= 340
        for item in page.locator('.method-hit').all():
            item.focus()
            assert abs(hint.evaluate('el=>el.getBoundingClientRect().top + scrollY')-y)<1, 'Hint moves with selected module'
            title=page.locator('#method-selection-title')
            assert title.evaluate('el=>el.clientHeight <= parseFloat(getComputedStyle(el).lineHeight)+1'), title.inner_text()
        page.keyboard.press('Escape')
        page.locator('#method-diagram').screenshot(path=str(OUT/'framework-stable-caption.png'))

        section=page.locator('#whole-body-feedback')
        heading=page.locator('#whole-body-title')
        expect(heading).to_be_visible()
        assert section.evaluate("el=>!el.closest('details')")
        assert heading.evaluate('el=>parseFloat(getComputedStyle(el).fontSize)')>=26
        panels=page.locator('.paradigm-panel')
        expect(panels).to_have_count(3)
        boxes=[x.bounding_box() for x in panels.all()]
        assert max(b['y'] for b in boxes)-min(b['y'] for b in boxes)<1
        # Use the original bitmap at the same scale in all three crop windows.
        crop_widths=[1000,1120,2020]
        scales=[box['width']/width for box,width in zip(boxes,crop_widths)]
        assert max(scales)-min(scales)<0.001
        for img in panels.locator('img').all():
            assert img.get_attribute('src')=='assets/motivation.webp', 'Comparison must use original pixels, never a redraw'
            img.scroll_into_view_if_needed()
        page.wait_for_function("[...document.querySelectorAll('.paradigm-panel img')].every(el=>el.complete && el.naturalWidth>0)")
        assert panels.locator('img').evaluate_all('els=>els.every(el=>el.naturalWidth===2400 && el.naturalHeight===2264)')
        expect(page.locator('.dataset-rate-label')).to_have_text('200 Hz')
        page.locator('.dataset-visual').screenshot(path=str(OUT/'dataset-200hz-desktop.png'))
        section.screenshot(path=str(OUT/'comparison-default.png'))
        ours=panels.nth(2)
        ours.hover()
        expect(panels.nth(0)).to_have_css('filter','grayscale(1)')
        expect(panels.nth(1)).to_have_css('opacity','0.25')
        expect(ours).to_have_css('opacity','1')
        section.screenshot(path=str(OUT/'comparison-highlight.png'))
        page.mouse.move(3,3)
        expect(panels.nth(0)).to_have_css('opacity','1')
        panels.nth(1).focus()
        expect(panels.nth(0)).to_have_css('filter','grayscale(1)')
        page.keyboard.press('Escape')
        expect(panels.nth(0)).to_have_css('opacity','1')
        for width in (390,320):
            page.set_viewport_size({'width':width,'height':844});page.wait_for_timeout(150)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        section.screenshot(path=str(OUT/'comparison-mobile.png'))
        page.locator('.dataset-visual').screenshot(path=str(OUT/'dataset-200hz-mobile.png'))
        assert errors==[],errors

        context=browser.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True, reduced_motion='reduce')
        mobile=context.new_page();mobile.goto(url,wait_until='networkidle')
        active=mobile.locator('.paradigm-panel').nth(2)
        active.tap()
        expect(active).to_have_attribute('aria-pressed','true')
        expect(mobile.locator('.paradigm-panel').nth(0)).to_have_css('opacity','0.25')
        active.tap()
        expect(mobile.locator('.paradigm-panel').nth(0)).to_have_css('opacity','1')
        browser.close()
    print('PASS: original-image crops at equal scale, 200 Hz label, fixed hint and title layout, comparison hover/focus/touch, responsive layout')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--url');args=parser.parse_args()
    if args.url:check(args.url)
    else:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
        Thread(target=server.serve_forever,daemon=True).start()
        try:check(f'http://127.0.0.1:{server.server_port}/')
        finally:server.shutdown()
