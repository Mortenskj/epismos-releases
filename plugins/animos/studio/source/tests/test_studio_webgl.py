"""Actual WebGL2 on software GPU (Xvfb + ANGLE SwiftShader), and interactive acceptance.
Invoke: xvfb-run -a env LIBGL_ALWAYS_SOFTWARE=1 python tests/test_studio_webgl.py
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT.parent/'aniMOS-Studio-Live-v0.1.html'
def range_set(page,css,value):page.locator(css).evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}",str(value))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--enable-webgl'])
 page=b.new_page(viewport={'width':1440,'height':960},device_scale_factor=1,accept_downloads=True)
 errors=[];logs=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:logs.append(m.text) if m.type=='error' else None)
 page.set_content(DOC.read_text(),wait_until='domcontentloaded')
 page.wait_for_function('window.__aniMOS_STUDIO_READY===true',timeout=20000)
 ev=page.evaluate('window.__aniMOS_STUDIO_EVIDENCE')
 print('RENDERER:',page.locator('#renderLabel').inner_text(),'EVIDENCE:',ev)
 assert ev['webgl']==True,ev
 assert ev['three']=='187'
 assert ev['triangles']>6000
 page.screenshot(path=str(ROOT/'preview-webgl-desktop.png'),full_page=True)
 range_set(page,'#depthRange',.75)
 range_set(page,'#heightRange',1.20)
 page.get_by_role('button',name='3/4',exact=True).click()
 page.wait_for_timeout(350)
 e2=page.evaluate('window.__aniMOS_STUDIO_EVIDENCE')
 print('AFTER CAMERA:',e2,'STATE:',page.evaluate('window.__aniMOS_STUDIO.getState().parameters'))
 page.screenshot(path=str(ROOT/'preview-webgl-edited.png'),full_page=True)
 page.locator('#directionInput').fill('Gør hoppet langsommere og stregen tyndere')
 page.locator('#applyTextBtn').click()
 assert 'langsommere' in page.locator('#parserMessage').inner_text()
 page.locator('#restartBtn').click()
 page.wait_for_timeout(700)
 e3=page.evaluate('window.__aniMOS_STUDIO_EVIDENCE')
 print('DURING PLAY:',e3)
 assert 0 < e3['progress']<.8
 page.locator('#playBtn').click()
 t=page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')
 page.wait_for_timeout(300)
 assert abs(page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')-t)<.01
 range_set(page,'#timelineSlider',760)
 assert abs(page.evaluate('window.__aniMOS_STUDIO.getState().timeline.progress')-.76)<.003
 with page.expect_download() as d:page.locator('#savePngBtn').click()
 d.value.save_as(str(ROOT/'tests/exported-webgl.png'))
 assert (ROOT/'tests/exported-webgl.png').stat().st_size>9000
 with page.expect_download() as d:page.locator('#savePresetBtn').click()
 d.value.save_as(str(ROOT/'tests/exported-webgl.json'))
 d=json.loads((ROOT/'tests/exported-webgl.json').read_text());assert d['parameters']['camera']=='hero'
 page.set_viewport_size({'width':390,'height':844})
 page.screenshot(path=str(ROOT/'preview-webgl-mobile.png'),full_page=True)
 assert not errors,errors
 print('PASS: native WebGL2 creation, Three r187 render, camera/material geometry editing, play/pause/scrub, PNG/JSON, mobile; errors:',errors,'console:',logs[:8])
 b.close()
