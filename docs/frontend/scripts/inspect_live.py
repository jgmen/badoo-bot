"""Inspeção visual local do Chromium já autenticado; não lê cookies nem envia votos.
Uso: .venv/bin/python docs/frontend/scripts/inspect_live.py inventory|capture|click|scroll|assets [argumento]
CDP padrão: http://127.0.0.1:9222. Capturas ficam fora do Git.
"""
import asyncio, json, sys, re, hashlib, os
os.environ["PW_TEST_SCREENSHOT_NO_FONTS_READY"]="1"
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
async def main():
 mode=sys.argv[1]; arg=sys.argv[2] if len(sys.argv)>2 else 'screen'
 async with async_playwright() as p:
  b=await p.chromium.connect_over_cdp('http://127.0.0.1:9222'); page=b.contexts[0].pages[0]
  if mode=='inventory':
   print(await page.locator('button,[role=button],nav,[data-qa]').evaluate_all('es=>es.filter(e=>e.getBoundingClientRect().width).map(e=>({tag:e.tagName,qa:e.getAttribute("data-qa"),role:e.getAttribute("role"),label:e.getAttribute("aria-label"),text:(e.innerText||"").slice(0,90),cls:e.getAttribute("class")})).slice(-180)'))
  elif mode=='click':
   await page.locator(arg).click(timeout=8000); await page.wait_for_timeout(1800); print((await page.locator('body').inner_text())[-7000:])
  elif mode=='scroll':
   await page.mouse.move(750,600); await page.mouse.wheel(0,int(arg)); await page.wait_for_timeout(1000)
  elif mode=='capture':
   await page.set_viewport_size({'width':390,'height':844} if arg.startswith('mobile') else {'width':1440,'height':1000})
   await page.evaluate('Promise.race([document.fonts.ready, new Promise(r=>setTimeout(r,2500))])'); await page.wait_for_timeout(700)
   (ROOT/'screenshots').mkdir(exist_ok=True)
   cdp=await page.context.new_cdp_session(page)
   shot=await cdp.send('Page.captureScreenshot', {'format':'png'})
   import base64
   (ROOT/'screenshots'/f'{arg}.png').write_bytes(base64.b64decode(shot['data']))
   data=await page.evaluate('''()=>{const props=['font-family','font-size','font-weight','line-height','color','background-color','border','border-radius','box-shadow','padding','gap','width','height','max-width','position']; return {route:location.pathname, viewport:{width:innerWidth,height:innerHeight,dpr:devicePixelRatio},elements:[...document.querySelectorAll('body,main,nav,h1,h2,button,[role="button"],[data-qa],input')].filter(e=>e.getBoundingClientRect().width&&e.getBoundingClientRect().height).map(e=>{let s=getComputedStyle(e),r=e.getBoundingClientRect(); return {tag:e.tagName,qa:e.getAttribute('data-qa'),class:e.getAttribute('class'),rect:{x:r.x,y:r.y,width:r.width,height:r.height},styles:Object.fromEntries(props.map(p=>[p,s.getPropertyValue(p)]))}})}}''')
   data['route']=re.sub(r'(/people-nearby)/.+',r'\1/[profile]',data['route'])
   (ROOT/'evidence'/f'{arg}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
   print('captured',arg,re.sub(r'(/people-nearby)/.+',r'\1/[profile]',data['route']),data['viewport'],len(data['elements']))
  elif mode=='assets':
   css=await page.evaluate('''()=>[...document.styleSheets].map(s=>{try{return {url:s.href,css:[...s.cssRules].map(r=>r.cssText).join('\\n')}}catch{return {url:s.href,css:null}}})''')
   manifest=[]
   for i,item in enumerate(css):
    content=item['css']
    if content is None and item['url']:
     response=await page.request.get(item['url']); content=await response.text()
    if content:
     name=f'styles-{i:02d}.css'; (ROOT/'assets'/name).write_text(content); manifest.append({'file':name,'source':item['url'] or 'inline style','sha256':hashlib.sha256(content.encode()).hexdigest()})
     for rule in re.findall(r'@font-face\s*\{[^}]+\}',content):
      match=re.search(r'data:font/woff2[^,]*,([^\"\)]+)',rule)
      weight=re.search(r'font-weight:\s*(\d+)',rule)
      if match and weight and 'Beausite Classic' in rule:
       import base64
       font_name=f'beausite-classic-{weight.group(1)}.woff2'; font_data=base64.b64decode(match.group(1))
       (ROOT/'assets'/font_name).write_bytes(font_data); manifest.append({'file':font_name,'source':name+' @font-face data URI','sha256':hashlib.sha256(font_data).hexdigest()})
   svgs=await page.locator('svg').evaluate_all('es=>es.map(e=>e.outerHTML)')
   (ROOT/'assets'/'icons-observed.json').write_text(json.dumps(list(dict.fromkeys(svgs)),ensure_ascii=False,indent=2))
   fonts=await page.evaluate('''()=>({declared:[...document.fonts].map(f=>({family:f.family,weight:f.weight,style:f.style,status:f.status})),loaded:performance.getEntriesByType('resource').filter(r=>/\\.(woff2?|ttf|otf)(\\?|$)/.test(r.name)).map(r=>r.name)})''')
   for url in fonts['loaded']:
    response=await page.request.get(url)
    if response.ok:
     name=urlparse(url).path.split('/')[-1]; (ROOT/'assets'/name).write_bytes(await response.body()); manifest.append({'file':name,'source':url})
   (ROOT/'evidence'/'fonts.json').write_text(json.dumps(fonts,indent=2)); (ROOT/'assets'/'manifest.json').write_text(json.dumps(manifest,indent=2)); print('saved styles',len(css),'SVG',len(svgs),'fonts',fonts)
  elif mode=='resize':
   w,h=map(int,arg.split('x')); await page.set_viewport_size({'width':w,'height':h}); await page.wait_for_timeout(1000)
if __name__ == '__main__':
 asyncio.run(main())
