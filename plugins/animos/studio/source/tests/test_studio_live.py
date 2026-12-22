"""Browser acceptance on sandboxed headless Chromium.
Tests the actual bundled Three.js with its Canvas2D projection fallback;
GPU/WebGL tests remain explicitly NOT_RUN in this environment.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT.parent/'aniMOS-Studio-Live-v0.1.html'

def range_set(page,css,value):
 page.locator(css).evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}",str(value))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--enable-webgl','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':960},device_scale_factor=1,accept_downloads=True)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(DOC.read_text(),wait_until='domcontentloaded')
 page.wait_for_function('window.__aniMOS_STUDIO_READY===true',timeout=16000)
 assert page.evaluate('window.__aniMOS_STUDIO_EVIDENCE.three')=='187'
 assert page.evaluate('window.__aniMOS_STUDIO_EVIDENCE.webgl') is False
 assert page.locator('#fallback').is_hidden(), 'live geometry projection should replace static fallback'
 assert not page.locator('#playBtn').is_disabled()
 assert page.evaluate('window.__aniMOS_STUDIO_EVIDENCE.triangles')>6000
 startshot=ROOT/'preview-live.png';page.screenshot(path=str(startshot),full_page=True)
 range_set(page,'#speedRange',.50)
 range_set(page,'#depthRange',.70)
 page.get_by_role('button',name='3/4',exact=True).click()
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.speed')==.5
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.camera')=='hero'
 page.locator('#directionInput').fill('Gør hoppet langsommere og stregen tyndere')
 page.locator('#applyTextBtn').click()
 parser=page.locator('#parserMessage').inner_text()
 assert 'langsommere' in parser and 'tyndere' in parser,parser
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.speed')<.5
 page.locator('#restartBtn').click()
 page.wait_for_timeout(500)
 e=page.evaluate('window.__aniMOS_STUDIO_EVIDENCE')
 print('AFTER PLAY',e)
 assert e['progress']>0 and e['progress']<.6
 page.locator('#playBtn').click()
 first=page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')
 page.wait_for_timeout(270)
 assert abs(page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')-first)<.005
 range_set(page,'#timelineSlider',760)
 assert abs(page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')-.76)<.005
 with page.expect_download() as d:page.locator('#savePresetBtn').click()
 d.value.save_as(str(ROOT/'tests/exported.json'))
 out=json.loads((ROOT/'tests/exported.json').read_text())
 assert out['schema']=='animos.studio.v1' and out['parameters']['camera']=='hero'
 with page.expect_download() as d:page.locator('#savePngBtn').click()
 d.value.save_as(str(ROOT/'tests/exported.png'))
 assert (ROOT/'tests/exported.png').stat().st_size>4500
 page.locator('#resetBtn').click()
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.depth')==.35
 page.locator('#importFile').set_input_files(str(ROOT/'tests/exported.json'))
 page.wait_for_function("window.__aniMOS_STUDIO.getState().parameters.camera==='hero'",timeout=3000)
 assert page.evaluate('window.__aniMOS_STUDIO.getState().parameters.camera')=='hero'
 page.locator('#copyPromptBtn').click()
 assert 'Scene-brief kopieret' in page.locator('#sceneMessage').inner_text()
 page.locator('#directionInput').fill('redesign the entire logo')
 page.locator('#applyTextBtn').click()
 assert 'Ingen understøttede kommandoer' in page.locator('#parserMessage').inner_text()
 page.screenshot(path=str(ROOT/'preview-edited.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':844})
 page.screenshot(path=str(ROOT/'preview-mobile.png'),full_page=True)
 print('PASS: live Three.js geometry+Canvas2D, play/pause/scrub, sliders/camera, local parser, unsupported instruction, export PNG+JSON, import, reset, responsive')
 print('pageErrors',errors)
 assert not errors,errors
 b.close()
