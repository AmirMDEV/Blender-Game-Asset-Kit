"""Run with RELAY_BROWSER set to a WebGL 2 browser executable."""
import io
import os
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright


URL = (Path(__file__).resolve().parents[1] / 'Gallery.html').as_uri()


def difference(a, b, crop=None):
    delta = ImageChops.difference(a, b)
    return sum(ImageStat.Stat(delta.crop(crop) if crop else delta).mean) / 3


def check(browser, width, height, audit=None):
    touch = width < 781
    page = browser.new_page(viewport=dict(width=width, height=height), has_touch=touch, is_mobile=touch)
    page.set_default_timeout(10000)
    problems = []
    page.on('pageerror', lambda error: problems.append(str(error)))
    page.on('requestfailed', lambda request: problems.append(request.url))
    loc = page.locator

    def activate(selector):
        if touch:
            loc(selector).tap()
        else:
            loc(selector).click()

    def inspect(name):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
        if audit:
            audit(page, name)
        assert not problems, problems

    def frame(model, level, name):
        loc(f'#orbit[data-state="{model}-{level}"]').wait_for()
        assert page.evaluate("document.getElementById('orbit').getContext('webgl2').getError()===0")
        inspect(f'{model}-{level}-{name}')
        return Image.open(io.BytesIO(loc('#stage').screenshot())).convert('RGB')

    for model in ('relay-03', 'morrow', 'luna-05', 'sol-08', 'sol-12', 'luna-02'):
        page.goto(URL + '#' + model)
        # A hash change alone does not trigger a new document load.
        if not loc(f'[data-id="{model}"][aria-current="true"]').count():
            activate(f'[data-id="{model}"]')
        activate('[data-mode="wire"]:is(button)')
        page.wait_for_function("""[...document.querySelectorAll('#wireGrid img')].filter(
             i=>i.complete&&i.naturalWidth>0).length===4""")
        assert page.evaluate("""k=>[optimized[k],inspections[k][0]].every((row,i)=>
               document.querySelectorAll('#wireGrid p')[i].textContent.includes(
                   row.triangles.toLocaleString('en-GB')+' triangles'))""", model)
        inspect(model + '-grid')
        for level in (0, 1, 2, 3):
            if level in (0, 3):
                activate(f'#wireGrid [data-level="{level}"][data-normal="off"]')
            else:
                activate(f'[data-lod="{level}"]')
                activate('#wireOff')
            off = frame(model, level, 'off')
            info = loc('#info').inner_text()
            activate('#wireOn')
            on = frame(model, level, 'on')
            assert difference(off, on) > 0, (model, level, 'unchanged shading')
            activate('#wireSplit')
            pair = frame(model, level, 'split')
            assert loc('#info').inner_text() == info
            assert loc('#before').inner_text() == 'Normal map off'
            assert loc('#after').inner_text() == 'Normal map on'
            w, h = pair.size
            left, right = (5, 58, w//2-6, h-52), (w//2+6, 58, w-5, h-52)
            errors = difference(pair, off, left), difference(pair, on, right)
            assert max(errors) < .05, (model, level, errors)
            loc('#split').press('ArrowRight')
            assert loc('#split').get_attribute('aria-valuenow') == '52'
            activate('#more')
            assert loc('#zoom').inner_text() == '125%'
            activate('#reset')
            assert loc('#zoom').inner_text() == '100%'
            assert loc('#split').get_attribute('aria-valuenow') == '50'
            print(width, model, level, 'off/on', round(difference(off, on), 4),
                  'split errors', *(round(n, 4) for n in errors), flush=True)
            if level == 2:
                activate('[data-lod="0"]')
        activate('#optimized')
        frame(model, 3, 'geometry')
        assert loc('#before').inner_text() == 'Original' and loc('#after').inner_text() == 'Optimised'
        assert loc('#edges').get_attribute('aria-pressed') == 'true'
        assert loc('#wireSplit').get_attribute('aria-pressed') == 'false'
        assert '→' in loc('#info').inner_text()
        activate('#wireSplit')
        activate('[data-id="relay-01"]')
        activate('[data-mode="orbit"]:is(button)')
        frame('relay-01', 0, 'no-map')
        for selector in ('#wireViews', '#wireGrid', '#split'):
            assert loc(selector).is_hidden(), selector
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ['RELAY_BROWSER'], headless=True)
        for size in ((1280, 960), (390, 844), (568, 320)):
            check(browser, *size)
        browser.close()
