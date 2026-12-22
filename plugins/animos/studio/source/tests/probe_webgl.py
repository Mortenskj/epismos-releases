from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
 for i,args in enumerate([['--ignore-gpu-blocklist','--enable-webgl','--use-gl=desktop'],['--ignore-gpu-blocklist','--enable-webgl','--use-gl=egl','--disable-gpu-sandbox'],['--enable-unsafe-swiftshader','--use-angle=swiftshader','--enable-webgl']]):
  try:
   b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--disable-dev-shm-usage']+args)
   page=b.new_page();page.set_content('<canvas id="c"></canvas>');print(i,page.evaluate('''()=>{let c=document.querySelector('canvas');return {gl2:!!c.getContext('webgl2'),gl1:!!c.getContext('webgl'),ua:navigator.userAgent}}'''));b.close()
  except Exception as e:print(i,str(e)[:240])
