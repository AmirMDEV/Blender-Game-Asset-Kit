"""Capture the gallery's actual four-pass Astra cover for GitHub."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def capture():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv('RELAY_BROWSER'), headless=True)
        page = browser.new_page(viewport={'width': 1600, 'height': 1300})
        page.goto((ROOT / 'Gallery.html').as_uri())
        page.add_style_tag(content='#stage {position:fixed;inset:0 auto auto 0;margin:0;width:800px;height:708px;z-index:100}')
        stage = page.locator('#stage[data-mode=cover]')
        stage.wait_for(timeout=8000)
        for layer in ('wire', 'grey', 'viewNormal', 'final'):
            stage.locator('#'+layer).evaluate('img => img.decode()')
        stage.screenshot(path=ROOT / 'docs/gallery/relay-original/cover.png')
        browser.close()


if __name__ == '__main__':
    capture()
