from playwright.sync_api import sync_playwright
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--enable-webgl','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1440,'height':960},device_scale_factor=1,accept_downloads=True)
 page_errors=[]
 page.on('pageerror',lambda e:page_errors.append(str(e)))
 page.set_content((ROOT.parent/'aniMOS-Studio-Live-v0.1.html').read_text(),wait_until='domcontentloaded')
 page.wait_for_function('window.__aniMOS_STUDIO && document.querySelector("#renderLabel").textContent!=="Starter renderer"',timeout=12000)
 assert page.locator('#fallback').is_visible(), 'sandbox expected WebGL failure'
 assert page.locator('#playBtn').is_disabled()
 page.locator('#speedRange').evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}", '0.50')
 page.locator('#depthRange').evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}", '0.70')
 page.get_by_role('button',name='3/4',exact=True).click()
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.speed')==.5
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.camera')=='hero'
 page.locator('#directionInput').fill('Gør hoppet langsommere og stregen tyndere')
 page.locator('#applyTextBtn').click()
 parser=page.locator('#parserMessage').inner_text()
 assert 'langsommere' in parser and 'tyndere' in parser,parser
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.speed')<.5
 page.locator('#timelineSlider').evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}", '760')
 assert abs(page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')-.76)<.005
 page.locator('#copyPromptBtn').click()
 print('COPY:',page.locator('#sceneMessage').inner_text())
 with page.expect_download() as d:page.locator('#savePresetBtn').click()
 dl=d.value;dl.save_as(str(ROOT/'tests/exported.json'))
 out=json.loads((ROOT/'tests/exported.json').read_text())
 assert out['schema']=='animos.studio.v1' and out['parameters']['camera']=='hero'
 page.locator('#resetBtn').click()
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.depth')==.35
 page.locator('#importFile').set_input_files(str(ROOT/'tests/exported.json'))
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.camera')=='hero'
 page.locator('#directionInput').fill('redesign the entire logo')
 page.locator('#applyTextBtn').click()
 assert 'Ingen understøttede kommandoer' in page.locator('#parserMessage').inner_text()
 page.screenshot(path=str(ROOT/'preview-fallback-edited.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':844})
 page.screenshot(path=str(ROOT/'preview-mobile.png'),full_page=True)
 print('PASS fallback, sliders, parser, unsupported command, export, import, reset. Errors:',page_errors)
 assert not page_errors,page_errors
 browser.close()
