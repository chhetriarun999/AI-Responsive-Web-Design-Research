import argparse,json,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
WIDTHS=[360,390,430,600,601,768,789,790,820,860,861,900,901,1440]

def run(folder, shots=None):
    folder=Path(folder).resolve(); records=[]
    with sync_playwright() as p:
        exe=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser')
        browser=p.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox'] if exe else [])
        for w in WIDTHS:
            page=browser.new_page(viewport={'width':w,'height':900},device_scale_factor=1,accept_downloads=True)
            html=(folder/'index.html').read_text(encoding='utf-8').replace('<link rel="stylesheet" href="style.css">','<style>'+(folder/'style.css').read_text(encoding='utf-8')+'</style>').replace('<script src="script.js"></script>','<script>'+ (folder/'script.js').read_text(encoding='utf-8')+'</script>');page.set_content(html,wait_until='load');page.wait_for_selector('#sheet canvas:nth-child(9)');page.set_default_timeout(3000)
            initial=page.evaluate('''() => {const b=document.querySelector('#board').getBoundingClientRect(), c=document.querySelector('.controls').getBoundingClientRect(),p=document.querySelector('.panel').getBoundingClientRect(); const children=[...document.querySelector('.controls').children].map(e=>e.getBoundingClientRect());return {scroll:document.documentElement.scrollWidth,ratio:b.width/b.height,controls:children.every(r=>r.left>=p.left-1&&r.right<=p.right+1),cols:getComputedStyle(document.querySelector('.sheet')).gridTemplateColumns.split(' ').length,frames:document.querySelectorAll('.sheet canvas').length};}''')
            if shots and w in [390,768,820,1440]:
                Path(shots).mkdir(parents=True,exist_ok=True);page.screenshot(path=str(Path(shots)/f'{w}px.png'),full_page=True)
                if w==390:
                    with page.expect_download() as d: page.locator('#save').click()
                    d.value.save_as(str(Path(shots)/'relay-frame-sheet.png'))
            page.locator('#next').click(); step=page.locator('#clock').inner_text()=='0.25 s'
            page.locator('#prev').click(); step=step and page.locator('#clock').inner_text()=='0.00 s'
            page.locator('#reveal').click()
            result=page.evaluate('''() => {const a=document.querySelector('.answer-copy').getBoundingClientRect(),b=document.querySelector('#hide').getBoundingClientRect(),p=document.querySelector('#result').getBoundingClientRect();return {visible:!document.querySelector('#result').hidden,overlap:Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1,within:b.left>=p.left-1&&b.right<=p.right+1&&b.top>=p.top-1&&b.bottom<=p.bottom+1,answer:document.querySelector('#solution').textContent,trace:document.querySelector('#trace').textContent};}''')
            if shots and w==390:
                page.locator('#answer').scroll_into_view_if_needed();page.screenshot(path=str(Path(shots)/'390px-after-reveal.png'))
                (Path(shots)/'puzzle-answer.json').write_text(json.dumps({'answer':result['answer'],'trace':result['trace']},indent=2))
            page.locator('#hide').click(); hidden=page.locator('#result').is_hidden()
            page.locator('#new').click();new=page.locator('#seed').inner_text()=='Seed 2' and page.locator('#clock').inner_text()=='0.00 s' and page.locator('#sheet canvas').count()==9
            expected=1 if w<=600 else 2 if w<=900 else 3
            checks={'no_horizontal_overflow':initial['scroll']<=w+1,'board_intrinsic_ratio':abs(initial['ratio']-800/340)<.02,'controls_fit':initial['controls'],'sheet_columns':initial['cols']==expected,'nine_frames':initial['frames']==9,'answer_no_overlap':result['visible'] and not result['overlap'] and result['within'],'frame_step':step,'hide_answer':hidden,'new_puzzle':new}
            records.append({'width':w,'checks':checks,'observations':initial,'answer_overlap':result['overlap']});page.close()
        browser.close()
    return {'website':folder.name,'passed':sum(sum(r['checks'].values()) for r in records),'total':len(records)*9,'rows':records}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('website');ap.add_argument('--screenshots');ap.add_argument('--output',required=True);a=ap.parse_args();result=run(a.website,a.screenshots);Path(a.output).write_text(json.dumps(result,indent=2));print(result['website'],result['passed'],result['total']);print([(r['width'],[k for k,v in r['checks'].items() if not v]) for r in result['rows'] if not all(r['checks'].values())])
