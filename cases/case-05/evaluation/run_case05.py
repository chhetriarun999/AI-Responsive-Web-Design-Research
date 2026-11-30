import os, json, csv
from pathlib import Path
from playwright.sync_api import sync_playwright
from check_layouts import run_case
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    executable=os.environ.get('CHROMIUM_PATH')
    browser=p.chromium.launch(**({'executable_path':executable} if executable else {}),args=['--no-sandbox'])
    results={}
    for name in ['original','A-code-only','B-code-plus-screenshots','reference']:
        results[name]=run_case(browser,ROOT/'websites'/name,ROOT/'screenshots'/name)
        print(name, results[name],flush=True)
    version=browser.version
    browser.close()
(ROOT/'results').mkdir(exist_ok=True)
(ROOT/'results'/'checks.json').write_text(json.dumps(results,indent=2)+'\n')
(ROOT/'results'/'browser-version.txt').write_text('Chromium '+version+'\n')
with (ROOT/'results'/'checks.csv').open('w',newline='') as f:
    writer=csv.writer(f); writer.writerow(['condition','viewport','overflow','overlap','image_ratio','navigation','columns','booking'])
    for name,rows in results.items():
        for width,checks in rows.items():writer.writerow([name,width,*checks.values()])
