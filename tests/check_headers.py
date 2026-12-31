"""Browser regression for the four-pass headers, including mobile and fullscreen."""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check(browser, url, width, height, audit=None):
    touch = width < 700
    page = browser.new_page(viewport=dict(width=width,height=height),has_touch=touch,
                            reduced_motion='reduce' if touch else 'no-preference')
    errors = []
    page.on('pageerror',lambda exc: errors.append(str(exc)))
    page.set_default_timeout(14000)
    page.goto(url,wait_until='domcontentloaded')
    loc = page.locator
    def inspect():
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if audit:
            assert not audit(page)
    def ready():
        page.wait_for_function("stage.dataset.mode==='cover' && selected?.id===location.hash.slice(1)")
        page.evaluate("Promise.all(['final','viewNormal','grey','wire'].map(id=>by(id).decode()))")
        assert loc('#wire').get_attribute('src').endswith('/reduced.webp')
        inspect()
    ready()
    sliders=loc('#cuts button')
    assert sliders.count()==3
    for i in range(3):
        slider=sliders.nth(i)
        before=float(slider.get_attribute('aria-valuenow'))
        slider.press('ArrowRight')
        assert float(slider.get_attribute('aria-valuenow'))==before+1
        slider.press('ArrowLeft')
        grip=slider.locator('span')
        grip.scroll_into_view_if_needed()
        rect=grip.bounding_box()
        x,y=rect['x']+rect['width']/2,rect['y']+rect['height']/2
        if touch:
            cdp=page.context.new_cdp_session(page)
            for event,dx in [('touchStart',0),('touchMove',16),('touchEnd',0)]:
                points=[] if event=='touchEnd' else [dict(x=x+dx,y=y)]
                cdp.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=points))
            cdp.detach()
        else:
            page.mouse.move(x,y)
            page.mouse.down()
            page.mouse.move(x+16,y,steps=4)
            page.mouse.up()
        page.wait_for_function('i=>!stage.classList.contains("dragging")',arg=i)
        assert float(slider.get_attribute('aria-valuenow'))>before, (width,i)
    loc('#expand').click()
    page.wait_for_function("document.fullscreenElement===viewer||viewer.classList.contains('expanded')")
    inspect()
    loc('button[data-mode="final"]').click()
    if touch:
        assert not loc('#stage').locator(':scope > div:not([id])').count()
    else:
        assert page.evaluate("stage.getAnimations({subtree:true}).length>0")
    loc('button[data-mode="cover"]').click()
    loc('#expand').click()
    page.wait_for_function("!document.fullscreenElement&&!viewer.classList.contains('expanded')")
    for key in ('sol-02','morrow','relay-041'):
        loc('button[data-mode="grey"]').click()
        loc('[data-id="'+key+'"]').click()
        ready()
        assert ('Optimised LOD 0' in loc('#caption').inner_text())==(key=='morrow')
    assert not errors,errors
    print(width,'pointer, keyboard, motion, fullscreen, cover selection OK',flush=True)
    page.close()


if __name__=='__main__':
    url = sys.argv[1] if len(sys.argv)>1 else (ROOT/'Gallery.html').as_uri()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.getenv('RELAY_BROWSER'),headless=True)
        for w,h in [(1280,900),(390,844),(568,320)]:
            check(b,url,w,h)
        b.close()
