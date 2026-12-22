"""Regenerate aniMOS icon PNGs from the canonical single-path SVG.

Dependencies: pip install cairosvg pillow
Run: python assets/render-icons.py
This script does not rewrite the canonical SVG or approved geometry.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import cairosvg
from PIL import Image, ImageDraw

P = Path(__file__).resolve().parent
svg_file = P / 'animos-mark.svg'
root = ET.parse(svg_file).getroot()
paths = root.findall('{http://www.w3.org/2000/svg}path')
assert len(paths) == 1, f'Expected exactly one path; found {len(paths)}'
assert len(re.findall(r'(?<![A-Za-z])[Mm](?=\s|\d|-)', paths[0].attrib.get('d',''))) == 1, 'Expected one move command'
assert paths[0].attrib.get('fill') == 'none'
assert paths[0].attrib.get('stroke') == '#E87543'
for size in (32,48,64,128,256,512,1024):
    cairosvg.svg2png(url=str(svg_file), write_to=str(P / f'animos-mark-{size}.png'),
                     output_width=size, output_height=size)
for size in (256,1024):
    bg=Image.new('RGBA',(size,size),(15,14,15,255))
    ImageDraw.Draw(bg).rounded_rectangle((0,0,size-1,size-1), radius=int(size*.22),fill=(22,19,18,255))
    bg.alpha_composite(Image.open(P / f'animos-mark-{size}.png').convert('RGBA'))
    bg.convert('RGB').save(P / f'animos-app-preview-{size}.png', quality=98)
print('Regenerated canonical PNG icons and dark-tile previews from', svg_file)
