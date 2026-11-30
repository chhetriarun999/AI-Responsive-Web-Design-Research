"""Independent layout checks for the controlled seed cases. Run from any directory."""
import argparse
import json
import os
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
VISIBLE = [390, 768, 1440]
HELD_OUT = [360, 430, 1024]
CHECK = """() => {
  const rect = s => document.querySelector(s).getBoundingClientRect();
  const img = document.querySelector('.hero-image');
  const nav = rect('.navigation');
  const heading = rect('h1'), copy = rect('.hero-copy');
  const a = rect('.room:nth-child(1)'), b = rect('.room:nth-child(2)'), c = rect('.room:nth-child(3)');
  const width = innerWidth;
  const columns = width <= 600 ? (b.top > a.bottom && c.top > b.bottom) : width <= 900 ? (Math.abs(a.top-b.top) <= 1 && c.top > a.bottom) : (Math.abs(a.top-b.top) <= 1 && Math.abs(a.top-c.top) <= 1);
  return {
    overflow: document.documentElement.scrollWidth <= width + 1,
    overlap: copy.top >= heading.bottom - 1,
    image_ratio: img.complete && img.naturalWidth > 0 && Math.abs(img.width/img.height - img.naturalWidth/img.naturalHeight) <= 0.03,
    navigation: [...document.querySelectorAll('.navigation a')].every(a => {const r=a.getBoundingClientRect();return r.top >= nav.top-1 && r.bottom <= nav.bottom+1 && r.left >= nav.left-1 && r.right <= nav.right+1;}),
    columns
  };
}"""

def run_case(browser, path, screenshot_dir=None):
    result = {}
    for width in VISIBLE + HELD_OUT:
        page = browser.new_page(viewport={'width': width, 'height': 900}, device_scale_factor=1)
        html = (path/'index.html').read_text(encoding='utf-8')
        css = (path/'style.css').read_text(encoding='utf-8')
        js = (path/'script.js').read_text(encoding='utf-8')
        img = base64.b64encode((path/'hotel.svg').read_bytes()).decode('ascii')
        html = html.replace('<link rel="stylesheet" href="style.css">', '<style>'+css+'</style>')
        html = html.replace('<script src="script.js"></script>', '<script>'+js+'</script>')
        html = html.replace('src="hotel.svg"', 'src="data:image/svg+xml;base64,'+img+'"')
        page.set_content(html, wait_until='load')
        checks = page.evaluate(CHECK)
        if screenshot_dir and width in VISIBLE:
            screenshot_dir.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(screenshot_dir/f'{width}px.png'), full_page=True, animations='disabled')
        page.locator('#arrival').fill('2027-01-15')
        page.locator('#guests').select_option('2')
        page.locator('#booking-form button').click()
        checks['booking'] = page.locator('#status').inner_text() == 'Demo request for 2 guest(s) on 2027-01-15.'
        result[str(width)] = checks
        page.close()
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--screenshots', action='store_true')
    parser.add_argument('--target', type=Path, help='Directory containing an AI-repaired index.html, CSS and assets')
    parser.add_argument('--output', type=Path, help='Optional JSON output path')
    args = parser.parse_args()
    truth = json.loads((ROOT/'evaluation'/'ground-truth.json').read_text())
    paths = [args.target] if args.target else [ROOT/'websites'/n for n in ['reference', *truth]]
    results = {}
    with sync_playwright() as p:
        executable = os.environ.get('CHROMIUM_PATH')
        browser = p.chromium.launch(**({'executable_path': executable} if executable else {}), args=['--no-sandbox'])
        for path in paths:
            r = run_case(browser, path, ROOT/'screenshots'/path.name if args.screenshots else None)
            results[path.name] = r
            for width, checks in r.items():
                failed = [k for k,v in checks.items() if not v]
                print(f'{path.name:10} {width:>4}px: {", ".join(failed) if failed else "PASS"}')
                if not args.target:
                    expected = [truth[path.name]] if path.name in truth and int(width) <= 600 else []
                    assert failed == expected, (path.name, width, failed, expected)
        browser.close()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(results, indent=2)+'\n')

if __name__ == '__main__':
    main()
