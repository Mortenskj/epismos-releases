from playwright.sync_api import sync_playwright
from pathlib import Path
import json
ROOT=Path('/mnt/data/aniMOS_Studio_v01')
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--no-sandbox'])
 page=browser.new_page(viewport={'width':1440,'height':950},device_scale_factor=1,accept_downloads=True)
 errors=[]; console=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:console.append(m.text) if m.type=='error' else None)
 page.goto('http://127.0.0.1:4173/',wait_until='domcontentloaded')
 try:page.wait_for_function('window.__aniMOS_STUDIO_READY === true',timeout=15000)
 except Exception:pass
 print('ready',page.evaluate('window.__aniMOS_STUDIO_READY??false'))
 print('renderLabel',page.locator('#renderLabel').inner_text())
 print('sceneMessage',page.locator('#sceneMessage').inner_text())
 print('status',page.evaluate('window.__aniMOS_STUDIO_EVIDENCE||null'))
 page.screenshot(path=str(ROOT/'preview-desktop.png'),full_page=True)
 if not page.evaluate('window.__aniMOS_STUDIO_READY??false'):
  print('ERRORS',errors[:10]); print('CONSOLE',console[:10]);raise SystemExit('Three failed')
 assert page.locator('#timeLabel').inner_text().startswith('3.40')
 page.locator('#speedRange').fill('0.50')
 page.locator('#depthRange').fill('0.70')
 page.get_by_role('button',name='3/4',exact=True).click()
 print('controls',page.evaluate('window.__aniMOS_STUDIO.getState()'))
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.speed')==0.5
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.camera')=='hero'
 page.locator('#directionInput').fill('Gør hoppet langsommere og stregen tyndere')
 page.locator('#applyTextBtn').click()
 print('parser',page.locator('#parserMessage').inner_text())
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.speed')<.5
 page.locator('#restartBtn').click()
 page.wait_for_timeout(450)
 evidence=page.evaluate('window.__aniMOS_STUDIO_EVIDENCE')
 print('afterPlay',evidence)
 assert evidence['progress']>0 and evidence['progress']<.6
 page.locator('#playBtn').click()
 first=page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')
 page.wait_for_timeout(250)
 assert abs(page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')-first)<.005
 page.locator('#timelineSlider').fill('760')
 assert abs(page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')-.76)<.005
 page.locator('#copyPromptBtn').click()
 print('copy',page.locator('#sceneMessage').inner_text())
 with page.expect_download() as d:page.locator('#savePresetBtn').click()
 dl=d.value
 print('json filename',dl.suggested_filename)
 dl.save_as(str(ROOT/'tests'/'exported.json'))
 out=json.loads((ROOT/'tests'/'exported.json').read_text())
 assert out['schema']=='animos.studio.v1' and out['parameters']['camera']=='hero'
 with page.expect_download() as d:page.locator('#savePngBtn').click()
 dl=d.value
 print('png',dl.suggested_filename)
 dl.save_as(str(ROOT/'tests'/'exported.png'))
 print('png bytes', (ROOT/'tests'/'exported.png').stat().st_size)
 assert (ROOT/'tests'/'exported.png').stat().st_size>4000
 page.locator('#resetBtn').click()
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.depth')==.35
 page.locator('#importFile').set_input_files(str(ROOT/'tests'/'exported.json'))
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.camera')=='hero'
 page.screenshot(path=str(ROOT/'preview-edited.png'),full_page=True)
 print('ERRORS',errors[:10], 'CONSOLE',console[:8])
 assert not errors, errors
 browser.close()
