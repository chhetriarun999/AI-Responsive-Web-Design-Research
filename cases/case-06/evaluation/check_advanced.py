import argparse,json,os,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
WIDTHS=[360,390,430,600,601,680,768,789,790,820,860,861,900,901,1024,1440]
VISIBLE=[390,768,820,1440]
INITIAL='''() => {
 const r=e=>e.getBoundingClientRect(), q=s=>document.querySelector(s);
 const inside=(a,b)=>b.left>=a.left-1&&b.right<=a.right+1&&b.top>=a.top-1&&b.bottom<=a.bottom+1;
 const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
 const nav=r(q('.navigation')), links=[...document.querySelectorAll('.navigation a')];
 const rooms=[...document.querySelectorAll('.room')].map(r),w=innerWidth,img=q('.hero-image');
 return {overflow:document.documentElement.scrollWidth<=w+1,
 heading_copy:r(q('.hero-copy')).top>=r(q('h1')).bottom-1,
 image_ratio:img.complete&&img.naturalWidth>0&&Math.abs(r(img).width/r(img).height-2)<=0.03,
 navigation:links.length===4&&links.every(e=>inside(nav,r(e))&&getComputedStyle(e).visibility==='visible'&&r(e).height>0&&r(e).width>0),
 columns:new Set(rooms.map(x=>Math.round(x.top))).size===(w<=600?3:w<=900?2:1)&&(w<=600||Math.abs(rooms[0].top-rooms[1].top)<=1),
 room_actions:[...document.querySelectorAll('.room-meta')].every(e=>{const a=r(e.querySelector('strong')),b=r(e.querySelector('a'));return !overlap(a,b)&&inside(r(e),a)&&inside(r(e),b)&&a.width>0&&b.width>0&&getComputedStyle(e.querySelector('a')).visibility==='visible';})};
}'''
RESULT='''() => {
 const s=document.querySelector('#status'),c=s.querySelector('.confirmation-code'),b=s.querySelector('.dismiss');
 if(!c||!b)return {confirmation_content:false,confirmation_layout:false};
 const sr=s.getBoundingClientRect(),cr=c.getBoundingClientRect(),br=b.getBoundingClientRect();
 const range=document.createRange();range.selectNodeContents(c);const text=[...range.getClientRects()];
 const inside=r=>r.left>=sr.left-1&&r.right<=sr.right+1&&r.top>=sr.top-1&&r.bottom<=sr.bottom+1;
 const overlaps=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
 return {confirmation_content:s.querySelector('p').textContent==='Demo request for 2 guest(s) on 2027-01-15.'&&c.textContent==='HARBOUR-20270115-2-CONFIRMATION-ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
 confirmation_layout:document.documentElement.scrollWidth<=innerWidth+1&&s.scrollWidth<=s.clientWidth+1&&c.scrollWidth<=c.clientWidth+1&&inside(cr)&&inside(br)&&text.length>0&&text.every(r=>inside(r)&&!overlaps(r,br))&&br.width>0&&br.height>0&&getComputedStyle(b).visibility==='visible'};
}'''
def run(browser,path,shots=None):
 rows={};page=browser.new_page(viewport={'width':390,'height':900},device_scale_factor=1,reduced_motion='reduce');page.set_default_timeout(2500)
 html=(path/'index.html').read_text(encoding='utf-8').replace('<link rel="stylesheet" href="style.css">','<style>'+(path/'style.css').read_text(encoding='utf-8')+'</style>').replace('<script src="script.js"></script>','<script>(()=>{\n'+(path/'script.js').read_text(encoding='utf-8')+'\n})();</script>').replace('src="hotel.svg"','src="data:image/svg+xml;base64,'+base64.b64encode((path/'hotel.svg').read_bytes()).decode()+'"')
 for w in WIDTHS:
  page.set_viewport_size({'width':w,'height':900});page.set_content(html,wait_until='load');page.evaluate("document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,0)");page.evaluate('document.fonts.ready');result=page.evaluate(INITIAL)
  if shots and w in VISIBLE:
   shots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(shots/f'{w}px.png'),full_page=True,animations='disabled')
  page.locator('#arrival').fill('2027-01-15');page.locator('#guests').select_option('2');page.locator('#booking-form button').click(timeout=2500);result.update(page.evaluate(RESULT))
  if shots and w==390:page.screenshot(path=str(shots/'390px-after-booking.png'),full_page=True,animations='disabled')
  try:
   page.locator('.dismiss').click(timeout=1500);result['dismiss_function']=page.locator('#status').inner_text()=='' and not page.locator('#booking').evaluate("e=>e.classList.contains('has-result')")
  except Exception:result['dismiss_function']=False
  rows[str(w)]=result;print(path.name,w,','.join(k for k,v in result.items() if not v) or 'PASS',flush=True)
 page.close();return rows
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--target',type=Path);p.add_argument('--output',type=Path);p.add_argument('--screenshots',action='store_true');a=p.parse_args();paths=[a.target] if a.target else [ROOT/'websites/reference',ROOT/'websites/case-06'];data={}
 with sync_playwright() as pw:
  exe=os.environ.get('CHROMIUM_PATH');b=pw.chromium.launch(**({'executable_path':exe} if exe else {}),args=['--no-sandbox']);print('Chromium',b.version)
  for path in paths:
   data[path.name]=run(b,path,ROOT/'screenshots'/path.name if a.screenshots else None)
   for w,checks in data[path.name].items():print(path.name,w,','.join(k for k,v in checks.items() if not v) or 'PASS')
  b.close()
 if a.output:a.output.write_text(json.dumps(data,indent=2)+'\n')
 if not a.target:assert all(v for r in data['reference'].values() for v in r.values()),'Reference must pass every check'
