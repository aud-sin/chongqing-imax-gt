from playwright.sync_api import sync_playwright
from pathlib import Path
import zipfile,csv,json
from PIL import Image
ref={(int(x['row']),int(x['seat']),float(x['ratio'])):[float(x[k])*(100 if k=='level_fraction' else 1) for k in ['H','V','level_fraction','center_up','center_yaw']] for x in csv.DictReader((Path(__file__).resolve().parents[2]/'data/audit.csv').read_text().splitlines()) if x['scenario']=='0'}
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1400,'height':840},offline=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
 page.goto(Path('GT345.html').resolve().as_uri())
 assert not errors,errors
 assert page.inner_text('#pos')=='9 排 17 座'
 data=page.evaluate('''()=>seats.flatMap(s=>[1.43,1.90,2.39].map(ar=>{let g=geometry(s,ar),[u,v,d]=g.camera(0,-1.155,7.22);if(Math.abs(u)+Math.abs(v)>1e-8||d<=0||g.camera(-1,-1.155,7.22)[0]<=0)throw Error("axes");return [s[0],s[1],ar,...g.metrics,g.yaw]}))''')
 assert len(data)==len(ref)==1035
 dif=[max(abs(a[i+3]-ref[tuple(a[:3])][i]) for a in data) for i in range(5)]
 print('errors',dif,flush=True);assert max(dif)<.0001
 for width,height in [(1400,840),(390,844),(320,640)]:
  page.set_viewport_size(dict(width=width,height=height))
  page.click('[title="9 排 17 座"]');page.click('#formats button:first-child');page.click('#reset')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  def shot(s):
   path=s+str(width)+'.png';page.screenshot(path=path);im=Image.open(path);im.thumbnail((720,600));im.save(path)
  shot('main')
  assert page.evaluate('''()=>buttons.every(b=>{let r=b.getBoundingClientRect();return r.width>4&&r.height>10})''')
  for r,n in [(11,33),(11,19),(6,1),(1,28),(1,1)]:
   page.click(f'[title="{r} 排 {n} 座"]')
   assert page.inner_text('#pos')==f'{r} 排 {n} 座'
   page.click('#fit')
   if (r,n)==(1,28):shot('edge')
  page.select_option('#row','9');page.select_option('#num','17');page.click('#reset')
  counts=[]
  for ar in ['1.43','1.90','2.39']:
   page.get_by_text(ar,exact=True).click()
   counts.append(page.evaluate('''()=>ctx.getImageData(0,0,cv.width,cv.height).data.filter((x,i)=>i%4===0&&x===224).length'''))
  print(width,counts);assert counts[0]>counts[1]>counts[2]>0
  page.click('#prev');assert page.inner_text('#pos')=='9 排 18 座'
 assert not errors,errors
 b.close()
