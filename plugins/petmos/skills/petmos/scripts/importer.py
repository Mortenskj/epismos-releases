"""Register reviewed source crops at one shared scale, preserving existing pixels.
No segmentation, rig recovery, generation, model calls or automatic visual QA.
"""
from __future__ import annotations
import importlib.util
import math
from pathlib import Path
import shutil
import tempfile
from PIL import Image, ImageChops, ImageDraw


def sibling(name):
    sp=importlib.util.spec_from_file_location('petmos_'+name,Path(__file__).with_name(name+'.py'))
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
q=sibling('queue');px=sibling('pixels')


def rectangle(box, size):
    q.require(isinstance(box,list) and len(box)==4 and all(type(v) is int for v in box),'Crop/region coordinates must be integers')
    x0,y0,x1,y1=box
    q.require(0<=x0<x1<=size[0] and 0<=y0<y1<=size[1],'Rectangle outside source')
    return tuple(box)


def alpha_regions(image, boxes):
    a=image.getchannel('A');result=[]
    for box in boxes:
        b=rectangle(box,image.size)
        result.append({'box':list(box),'nonzero_alpha_pixels':sum(a.crop(b).histogram()[1:])})
    return result


def temporal_diagnostics(paths, holds_after=None, loop=False):
    images=[px.load_rgba(Path(path)) for path in paths]
    q.require(images and len({i.size for i in images})==1,'Registered frame sequence required')
    holds=[] if holds_after is None else holds_after
    q.require(isinstance(holds,list) and len(set(holds))==len(holds) and all(type(i) is int and 0<=i<len(images)-1 for i in holds),'Invalid declared holds')
    # Ignore meaningless RGB differences under fully transparent pixels.
    visible=[i.convert('RGBa').convert('RGBA') for i in images]
    delta=lambda a,b:px.changed_mask(a,b).histogram()[255]
    ds=[delta(a,b) for a,b in zip(visible,visible[1:])]
    unexpected=[i for i,n in enumerate(ds) if n==0 and i not in holds]
    q.require(type(loop) is bool,'Playback loop must be boolean')
    seam=delta(visible[-1],visible[0])
    positive=sorted(x for x in ds if x>0)
    median=positive[len(positive)//2] if positive else 0
    ratio=round(seam/median,3) if median else (0 if seam==0 else None)
    # Advisory only. One-frame hard cuts, effects and legitimate rapid gags can
    # be visually intentional. This is a REVIEW gate, not motion approval.
    seam_warning=bool(loop and median>0 and seam>max(64,3*median))
    return {'ok':not unexpected,'scope':'TEMPORAL_PIXEL_DIAGNOSTICS_NOT_MOTION_APPROVAL',
            'loop':loop,'loop_seam_review_required':seam_warning,'seam_vs_median_adjacent':ratio,
            'review_flags':['LARGE_LOOP_SEAM'] if seam_warning else [],
            'unexpected_duplicate_after':unexpected,'declared_holds_after':holds,
            'adjacent_changed_pixels':ds,'seam_changed_pixels':seam,
            'motion_semantics':'VISUAL_REVIEW_REQUIRED'}


def extract(root, source, mapping, geometry, output_relative):
    root=Path(root).resolve();px.validate_geometry(geometry)
    q.require(isinstance(mapping,dict) and mapping.get('schema')=='petmos.crop-map/1','Unknown crop map')
    allowed={'schema','source','reviewed','reviewer','evidence','registration_policy','shared_scale','empty_regions','crops','contract_sha256','job_id','upscale_authorization','gutter_px'}
    q.require(set(mapping)<=allowed,'Unsupported crop-map fields')
    q.require(mapping.get('source')==source and q.file_ref(root,source['path'])==source,'Crop map/source hash mismatch')
    q.require(mapping.get('reviewed') is True and all(isinstance(mapping.get(k),str) and mapping[k].strip() for k in ('reviewer','evidence')),'Review actual crops and reference anchors first')
    q.require(mapping.get('registration_policy')=='reference_anchor_preserve_motion','Do not realign each pose to its instantaneous bbox')
    scale=mapping.get('shared_scale',1)
    q.require(type(scale) in (int,float) and math.isfinite(scale) and 0<scale<=4,'Invalid shared scale')
    if scale>1:q.require(isinstance(mapping.get('upscale_authorization'),str) and mapping['upscale_authorization'].strip(),'No undeclared upscaling')
    items=mapping.get('crops');q.require(isinstance(items,list) and 1<=len(items)<=8,'One to eight reviewed poses per source')
    q.require(geometry['canvas'][0]*geometry['canvas'][1]*len(items)<=64*1024*1024,'Frame memory budget exceeded')
    dest=q.safe_path(root,output_relative,must_exist=False)
    q.require(not dest.exists(),'Use a new import revision')
    im=px.load_rgba(q.safe_path(root,source['path']))
    regions=alpha_regions(im,mapping.get('empty_regions',[]))
    q.require(all(x['nonzero_alpha_pixels']==0 for x in regions),'Nontransparent expected-empty source region')
    frames=[];transforms=[];boxes=[]
    for item in items:
        q.require(isinstance(item,dict) and set(item)=={'box','reference_anchor'},'Use only box and reference_anchor per crop; scale is shared')
        box=rectangle(item.get('box'),im.size)
        q.require(box not in boxes,'Duplicate source crop; declare a hold in timing instead');boxes.append(box)
        anchor=item.get('reference_anchor')
        q.require(isinstance(anchor,list) and len(anchor)==2 and all(type(v) is int for v in anchor),'Integer source reference anchor required')
        q.require(box[0]<=anchor[0]<=box[2] and box[1]<=anchor[1]<=box[3],'Anchor outside crop')
        crop=im.crop(box);a=crop.getchannel('A');w,h=crop.size
        borders=[(0,0,w,1),(0,0,1,h),(w-1,0,w,h),(0,h-1,w,h)]
        q.require(all(a.crop(b).getbbox() is None for b in borders),'Crop border occupied: revise map; do not cut glow/effects')
        q.require(a.getbbox() is not None,'Empty pose crop')
        cw,ch=max(1,round(w*scale)),max(1,round(h*scale))
        if scale!=1:
            # Premultiplied interpolation, then straight-alpha output; one shared scale.
            crop=crop.convert('RGBa').resize((cw,ch),Image.Resampling.LANCZOS).convert('RGBA')
        target=geometry['pivot'];offset=[target[0]-round((anchor[0]-box[0])*scale),target[1]-round((anchor[1]-box[1])*scale)]
        bounds=crop.getchannel('A').getbbox()
        q.require(bounds and 0<=bounds[0]+offset[0] and bounds[2]+offset[0]<=geometry['canvas'][0]
                  and 0<=bounds[1]+offset[1] and bounds[3]+offset[1]<=geometry['canvas'][1],'Registered foreground would clip; no silent fit-to-fill')
        frame=Image.new('RGBA',tuple(geometry['canvas']),(0,0,0,0));frame.paste(crop,tuple(offset))
        frames.append(frame);transforms.append({'source_box':list(box),'reference_anchor':anchor,'shared_scale':scale,'offset':offset})
    # Frame maps must account for EVERY nontransparent source pixel. Otherwise
    # an extra poster panel, character form or scene could be silently omitted.
    coverage=Image.new('L',im.size,0);paint=ImageDraw.Draw(coverage)
    for box in boxes:paint.rectangle((box[0],box[1],box[2]-1,box[3]-1),fill=255)
    alpha=im.getchannel('A')
    unassigned=ImageChops.multiply(alpha,ImageChops.invert(coverage))
    q.require(sum(unassigned.histogram()[1:])==0,
              'SOURCE_SCOPE_FAIL: visible pixels outside reviewed crop regions; inspect additional rows/stages/scene')
    # The source_strip uses a single horizontal row, not overlapping panel tiles.
    q.require(all(a[0]<b[0] and a[2]<=b[0] for a,b in zip(boxes,boxes[1:])),
              'CROP_MAP_SCOPE_FAIL: crops must be nonoverlapping left-to-right')
    # Nonempty gutters between crops. Sample full height so a stray caption or
    # additional decorative content in a gutter is a measurable failure.
    gutter_px=int(mapping.get('gutter_px',4))
    q.require(1<=gutter_px<=min(im.size), 'Invalid gutter pixel requirement')
    for left,right in zip(boxes,boxes[1:]):
        cut_left=max(0,left[2]-gutter_px//2)
        cut_right=min(im.width,right[0]+(gutter_px+1)//2)
        q.require(cut_right-cut_left>=gutter_px and
                  sum(alpha.crop((cut_left,0,cut_right,im.height)).histogram()[1:])==0,
                  'GUTTER_FAIL: no clean transparent separation between consecutive poses')
    # Validate the entire job before producing any final files; publish atomically.
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.import-',dir=str(dest.parent)))
    try:
        for i,frame in enumerate(frames):frame.save(tmp/f'frame_{i+1:03d}.png',format='PNG')
        q.require(q.file_ref(root,source['path'])==source,'Source changed during extraction')
        tmp.rename(dest)
    finally:
        if tmp.exists():shutil.rmtree(tmp)
    paths=[(dest/f'frame_{i+1:03d}.png').relative_to(root).as_posix() for i in range(len(frames))]
    return {'schema':'petmos.import/1','source':source,'map_sha256':q.digest(q.canonical(mapping)),
            'frames':[q.file_ref(root,path) for path in paths],'transforms':transforms,
            'empty_regions':regions,'resampling':'NONE' if scale==1 else 'SHARED_SCALE_PREMULTIPLIED_LANCZOS',
            'visual_identity':'NOT_RUN','motion_review':'NOT_RUN'}
