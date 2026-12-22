"""Build a truly self-contained offline HTML file from the reviewed source files.
The release's Three.js r187 modules are embedded verbatim as inert script content
and imported as blob URLs only at runtime. No CDN or model/API calls.
"""
from pathlib import Path
import html
import base64
ROOT=Path(__file__).resolve().parent
source=(ROOT/'index.html').read_text(encoding='utf-8')
css=(ROOT/'studio.css').read_text(encoding='utf-8')
js=(ROOT/'studio.mjs').read_text(encoding='utf-8')
core=(ROOT/'vendor/three.core.js').read_text(encoding='utf-8')
mod=(ROOT/'vendor/three.module.js').read_text(encoding='utf-8')
svg=(ROOT/'assets/animos-mark.svg').read_text(encoding='utf-8')
# inert script blocks must escape any closing script literal; no dynamic executable user input
for name,content in [('JS core',core),('Three module',mod)]:
 if '</script' in content.lower():
  raise ValueError(f'Unexpected script terminator in {name}')
source=source.replace('<link rel="icon" type="image/svg+xml" href="./assets/animos-mark.svg">','<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()+'">')
source=source.replace('<link rel="stylesheet" href="./studio.css">','<style>\n'+css+'\n</style>')
source=source.replace('src="./assets/animos-mark.svg"','src="data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()+'"')
source=source.replace('<script type="module" src="./studio.mjs"></script>', '<script type="text/plain" id="inline-three-core">'+core+'</script>\n<script type="text/plain" id="inline-three-module">'+mod+'</script>\n<script type="module">\n'+js+'\n</script>')
assert 'src="./assets/' not in source
out=ROOT.parent/'aniMOS-Studio-Live-v0.1.html'
out.write_text(source,encoding='utf-8')
print(out, out.stat().st_size,'bytes')
