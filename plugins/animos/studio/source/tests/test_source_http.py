from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse,unquote
from mimetypes import guess_type
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--enable-webgl'])
 context=browser.new_context(viewport={'width':1280,'height':900})
 served=[]
 def serve(route):
  path=unquote(urlparse(route.request.url).path).lstrip('/') or 'index.html'
  target=(ROOT/path).resolve()
  if not target.is_relative_to(ROOT.resolve()) or not target.exists():
   return route.fulfill(status=404,body='not found')
  ctype=guess_type(target.name)[0] or 'application/octet-stream'
  if path.endswith('.mjs'):ctype='text/javascript'
  served.append(path)
  route.fulfill(status=200,body=target.read_bytes(),content_type=ctype)
 context.route('**/*',serve)
 page=context.new_page();errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
 try:
  page.goto('https://animos.test/',timeout=20000)
  page.wait_for_function('window.__aniMOS_STUDIO_READY===true',timeout=20000)
  print('ready',page.locator('#renderLabel').inner_text(),'served',served,'errors',errors)
  assert page.evaluate('window.__aniMOS_STUDIO_EVIDENCE.webgl')==True
  assert 'vendor/three.module.js' in served
  assert 'vendor/three.core.js' in served
  assert not errors
 except Exception as e:
  print('FAIL SOURCE',str(e)[:600],served,errors)
  raise
 browser.close()
