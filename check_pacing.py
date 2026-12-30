"""Measure empty-page callback pacing without touching any build or release evidence."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
import kit
from web_smoke import summary

CLOCK = """
seconds => new Promise((resolve, reject) => {
  const intervals = [];
  const timeout = setTimeout(() => reject(Error("Clock stalled")), seconds*3000+20000);
  let first, last, warmup=5;
  function frame(now) {
    if (document.hidden) return reject(Error("Lost visibility"));
    if (warmup>0) { warmup--; requestAnimationFrame(frame); return; }
    if (last===undefined) first=now;
    else intervals.push(now-last);
    last=now;
    if (now-first >= seconds*1000) {
      clearTimeout(timeout);
      resolve(intervals);
    } else requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})
"""


def measure(seconds):
    exe = Path(kit.program('RELAY_BROWSER','chromium')).resolve(strict=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(exe), headless=True,
                                     args=['--enable-gpu'], chromium_sandbox=True)
        page = browser.new_page(viewport={'width':1280, 'height':720},
                                device_scale_factor=1, service_workers='block')
        intervals = page.evaluate(CLOCK, seconds)
        version = browser.version
        browser.close()
    return dict(scope='Desktop requestAnimationFrame on an empty page, no WebGL scene',
                browser=exe.name, version=version, measuredSeconds=sum(intervals)/1000,
                summary=summary(intervals))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=int, default=30)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if not 2 <= args.seconds <= 300:
        parser.error('Expected 2 to 300 seconds')
    report = measure(args.seconds)
    if args.out:
        kit.save(args.out, report)
    print(json.dumps(report))
