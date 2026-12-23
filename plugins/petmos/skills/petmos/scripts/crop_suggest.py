"""Safe proposal of one-row crop regions from EXISTING transparent pixel sources.
Returns REVIEW_REQUIRED. No generated art, no approval, no implicit rig recovery.
"""
from __future__ import annotations
import argparse,importlib.util,json
from pathlib import Path
from PIL import Image

def sibling(n):
 s=importlib.util.spec_from_file_location('petmos_'+n,Path(__file__).with_name(n+'.py'))
 m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=sibling('queue');px=sibling('pixels')

def propose(source:Path,poses:int,padding:int=4,min_gap:int=4)->dict:
 q.require(type(poses) is int and 2<=poses<=8 and type(padding) is int and 1<=padding<=32 and type(min_gap) is int and min_gap>=1,'Invalid suggestion parameters')
 im=px.load_rgba(Path(source));a=im.getchannel('A');w,h=im.size
 # Any positive alpha is content; do not quietly ignore low-opacity wash.
 bands=[];start=None
 # Pillow computes the alpha projection in native code. This matters for large
 # source strips; no Python width*height pixel-access loop is needed.
 cols,_=a.getprojection()
 for x,occupied in enumerate(cols):
  if occupied and start is None:start=x
  elif not occupied and start is not None:
   bands.append((start,x));start=None
 if start is not None:bands.append((start,w))
 if len(bands)!=poses:
  return {'status':'NEEDS_MANUAL_CROP','reason':f'Found {len(bands)} nonempty column islands for {poses} poses; merged glows/sparks must be reviewed','observed_column_islands':bands,'approved':False,'source_sha256':px.ref(Path(source))['sha256']}
 crops=[];empty=[]
 # One shared ground line: a per-pose lowest pixel would pull every jump down to the floor.
 ground=a.getbbox()[3]
 for i,(left,right) in enumerate(bands):
  x0=max(0,left-padding);x1=min(w,right+padding)
  sub_bbox=a.crop((left,0,right,h)).getbbox()
  q.require(sub_bbox is not None,'Empty crop island')
  y0=max(0,sub_bbox[1]-padding);y1=min(h,ground+padding)
  if not (x0>0 and x1<w and y0>0 and y1<h):
   return {'status':'NEEDS_MANUAL_CROP','reason':'Candidate touches source edge; safe crop padding unavailable','approved':False}
  if i>0:
   last_right=bands[i-1][1];gap=left-last_right
   if gap < 2*padding+min_gap:
    return {'status':'NEEDS_MANUAL_CROP','reason':'Insufficient transparent gutter for padded crops','approved':False}
   mid_start=last_right+padding;mid_end=left-padding
   empty.append([mid_start,0,mid_end,h])
  # Anchor is an estimate, not a validated foot/contact landmark.
  crops.append({'box':[x0,y0,x1,y1],'reference_anchor':[int((left+right)//2),ground]})
 return {'status':'REVIEW_REQUIRED','schema':'petmos.crop-map/1', 'reviewed':False,
         'source_sha256':px.ref(Path(source))['sha256'],'crops':crops,'empty_regions':empty,
         'registration_policy':'reference_anchor_preserve_motion','shared_scale':1,
         'review_instructions':'Inspect every proposed crop and anchor against source pixels and motion; only human/host reviewer may mark reviewed=true. Update the exact source reference and output path before use.','approved':False}

def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--poses',type=int,required=True);p.add_argument('--padding',type=int,default=4);p.add_argument('--gutter',type=int,default=4);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 try:
  result=propose(a.source,a.poses,a.padding,a.gutter)
  q.require(not a.output.exists() and not a.output.is_symlink(),'Write a new crop suggestion')
  a.output.parent.mkdir(parents=True,exist_ok=True);q.atomic_json(a.output,result)
  print(json.dumps({'status':result['status'],'output':str(a.output)}));return 0 if result['status']=='REVIEW_REQUIRED' else 2
 except (ValueError,OSError,TypeError) as e:
  print(json.dumps({'status':'BLOCKED','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
