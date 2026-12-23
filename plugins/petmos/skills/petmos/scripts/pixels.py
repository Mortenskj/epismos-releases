"""Measured pixel utilities for existing artwork. Never generates character art.

Exact masks protect RGBA pixels. Geometry tests are not identity/motion tests.
Pillow is required; no dependencies are installed, no network is used.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
from PIL import Image, ImageChops

MAX_PIXELS = 16_777_216

class PixelError(ValueError):
    pass

def need(ok, message):
    if not ok:
        raise PixelError(message)

def ref(path: Path) -> dict:
    return {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'bytes':path.stat().st_size}

def load_rgba(path: Path) -> Image.Image:
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'An accessible regular image file is required')
    need(path.stat().st_size <= 64*1024*1024, 'Image file exceeds local limit')
    with Image.open(path) as im:
        need(im.width*im.height <= MAX_PIXELS, 'Image exceeds pixel budget')
        need(im.mode == 'RGBA', 'Expected RGBA; do not silently hide an RGB/palette encoding error. For finished drawings on a flat background use from_drawings.py')
        need(getattr(im, 'n_frames', 1)==1, 'Use separate still frames, not an animated source container')
        im.load()
        return im.copy()

def validate_geometry(g: dict) -> None:
    need(isinstance(g,dict), 'Missing geometry')
    c=g.get('canvas')
    need(isinstance(c,list) and len(c)==2 and all(type(x) is int and 1<=x<=8192 for x in c) and c[0]*c[1]<=MAX_PIXELS,'Invalid canvas')
    p=g.get('pivot')
    need(isinstance(p,list) and len(p)==2 and all(type(x) is int for x in p) and 0<=p[0]<=c[0] and 0<=p[1]<=c[1],'Invalid pivot metadata')
    need(g.get('alpha_mode')=='straight','Profile must explicitly declare straight alpha; visual validation still required')
    need(type(g.get('alpha_threshold')) is int and 0<=g['alpha_threshold']<255,'Invalid alpha threshold')
    need(type(g.get('ground_y')) is int and 0<=g['ground_y']<c[1],'Invalid grounding row')
    need(type(g.get('airborne_lift_max',0)) is int and 0<=g.get('airborne_lift_max',0)<c[1],'Invalid lift maximum')
    h=g.get('reference_height_px')
    need(h is None or (type(h) is int and 1<=h<=c[1]),'Invalid measured reference height')
    t=g.get('height_tolerance',0.02)
    need(type(t) in (int,float) and math.isfinite(t) and 0<=t<=1,'Invalid height tolerance')

def inspect_frame(path: Path, geometry: dict, airborne: bool = False) -> dict:
    validate_geometry(geometry)
    im=load_rgba(Path(path)); alpha=im.getchannel('A'); threshold=geometry['alpha_threshold']
    body=alpha.point(lambda a: 255 if a>threshold else 0).getbbox()
    all_bbox=alpha.getbbox();w,h=im.size
    checks={'dimensions':list(im.size)==geometry['canvas'], 'rgba':True,
            'has_transparency':alpha.getextrema()[0]==0, 'nonempty_body':body is not None,
            'safe_edge':all_bbox is not None and all_bbox[0]>0 and all_bbox[1]>0 and all_bbox[2]<w and all_bbox[3]<h}
    y=None if body is None else body[3]-1
    lo=geometry['ground_y']-(geometry.get('airborne_lift_max',0) if airborne else 0)
    checks['baseline']=y is not None and lo<=y<=geometry['ground_y']
    height=None if body is None else body[3]-body[1]
    rh=geometry.get('reference_height_px')
    if rh is not None:
        checks['height']=height is not None and abs(height-rh)/rh<=geometry.get('height_tolerance',0.02)
    return {'ok':all(checks.values()),'scope':'FRAME_GEOMETRY_ONLY','checks':checks,'file':ref(Path(path)),
            'bbox_alpha_gt_threshold':body,'baseline_y':y,'height_px':height,'airborne':airborne,
            'alpha_mode_evidence':'DECLARED_ONLY; cannot prove arbitrary pixel provenance',
            'reference_height_check':'NOT_RUN' if rh is None else 'PASS' if checks['height'] else 'FAIL',
            'visual_identity':'NOT_RUN','motion_quality':'NOT_RUN'}

def inspect_sequence(paths: list[Path], geometry: dict, timing_ms: list[int], airborne_indices: list[int] | None = None) -> dict:
    need(isinstance(paths,list) and 1<=len(paths)<=512,'Invalid frame count')
    need(isinstance(timing_ms,list) and len(timing_ms)==len(paths) and all(type(x) is int and 1<=x<=60000 for x in timing_ms),'Frame timing must contain one positive integer per frame')
    air=airborne_indices or []
    need(isinstance(air,list) and len(set(air))==len(air) and all(type(i) is int and 0<=i<len(paths) for i in air),'Invalid airborne indices')
    frames=[inspect_frame(p,geometry,i in air) for i,p in enumerate(paths)]
    return {'ok':all(f['ok'] for f in frames),'scope':'SEQUENCE_GEOMETRY_ONLY','checks':{'frame_geometry':all(f['ok'] for f in frames),'timing':True},'frames':frames,'timing_ms':timing_ms,'airborne_indices':air,'visual_identity':'NOT_RUN','motion_quality':'NOT_RUN','runtime_acceptance':'NOT_RUN'}

def binary_mask(path: Path, size: tuple[int,int]) -> Image.Image:
    p=Path(path);need(p.is_file() and not p.is_symlink(),'Mask missing or symlinked')
    with Image.open(p) as im:
        need(im.mode=='L' and im.size==size,'Edit mask must be same-size grayscale L')
        hist=im.histogram();need(sum(hist[1:255])==0,'Exact mask must be binary 0/255; authorize a wider edit zone for feathering')
        return im.copy()

def changed_mask(a: Image.Image,b: Image.Image) -> Image.Image:
    d=ImageChops.difference(a,b).split();m=d[0]
    for channel in d[1:]:m=ImageChops.lighter(m,channel)
    return m.point(lambda x:255 if x else 0)

def locked_delta(source: Path, candidate: Path, edit_mask: Path) -> dict:
    a,b=load_rgba(Path(source)),load_rgba(Path(candidate));need(a.size==b.size,'Pixel lock requires the same registration and dimensions')
    mask=binary_mask(Path(edit_mask),a.size);diff=changed_mask(a,b)
    outside=ImageChops.multiply(diff,ImageChops.invert(mask)).histogram()[255]
    inside=ImageChops.multiply(diff,mask).histogram()[255]
    return {'ok':outside==0,'scope':'EXACT_RGBA_OUTSIDE_DECLARED_EDIT_MASK','outside_changed_pixels':outside,'inside_changed_pixels':inside,'source':ref(Path(source)),'candidate':ref(Path(candidate)),'mask':ref(Path(edit_mask))}

def enforce_edit_zone(source: Path,candidate: Path,edit_mask: Path,output: Path) -> dict:
    source,candidate,edit_mask,output=map(Path,(source,candidate,edit_mask,output))
    need(not output.exists() and not output.is_symlink(),'Write a new revision; do not overwrite any existing path')
    need(output.suffix.lower()=='.png','Use a lossless PNG output')
    need(output.resolve() not in {p.resolve() for p in (source,candidate,edit_mask)},'Source overwrite forbidden')
    a,b=load_rgba(source),load_rgba(candidate);need(a.size==b.size,'Images must share registration')
    mask=binary_mask(edit_mask,a.size)
    output.parent.mkdir(parents=True,exist_ok=True)
    Image.composite(b,a,mask).save(output,format='PNG')
    result=locked_delta(source,output,edit_mask);need(result['ok'],'Exact outside-mask preservation failed')
    result['note']='Structural pixel preservation only; mask boundaries and identity need visual review.'
    return result

def compose_layers(paths: list[Path],canvas: list[int],output: Path) -> dict:
    need(isinstance(canvas,list) and len(canvas)==2 and all(type(x) is int and x>0 for x in canvas) and canvas[0]*canvas[1]<=MAX_PIXELS,'Invalid canvas')
    need(1<=len(paths)<=64,'Invalid layer count');output=Path(output)
    need(not output.exists() and not output.is_symlink(),'Use a new output path')
    need(output.suffix.lower()=='.png','Use PNG')
    frames=[load_rgba(Path(p)) for p in paths];need(all(list(im.size)==canvas for im in frames),'All supplied layers must already share declared registration')
    im=Image.new('RGBA',tuple(canvas),(0,0,0,0))
    for layer in frames:im=Image.alpha_composite(im,layer)
    output.parent.mkdir(parents=True,exist_ok=True);im.save(output,format='PNG')
    return {'ok':True,'scope':'DETERMINISTIC_SUPPLIED_LAYER_COMPOSITE','inputs':[ref(Path(p)) for p in paths],'output':ref(output),'alpha_mode':'straight','visual_review':'NOT_RUN'}

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='op',required=True)
    i=sub.add_parser('inspect');i.add_argument('image',type=Path);i.add_argument('--geometry',type=Path,required=True);i.add_argument('--airborne',action='store_true')
    for name in ['compare-lock','enforce-lock']:
        c=sub.add_parser(name);c.add_argument('source',type=Path);c.add_argument('candidate',type=Path);c.add_argument('mask',type=Path)
        if name=='enforce-lock':c.add_argument('output',type=Path)
    a=p.parse_args()
    try:
        if a.op=='inspect':out=inspect_frame(a.image,json.loads(a.geometry.read_text()),a.airborne)
        elif a.op=='compare-lock':out=locked_delta(a.source,a.candidate,a.mask)
        else:out=enforce_edit_zone(a.source,a.candidate,a.mask,a.output)
        print(json.dumps(out,indent=2));return 0 if out['ok'] else 1
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)}));return 2

if __name__=='__main__':raise SystemExit(main())
