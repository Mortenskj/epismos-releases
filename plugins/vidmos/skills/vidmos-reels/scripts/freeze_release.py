#!/usr/bin/env python3
"""Prepare and optionally render a CFR play -> card hold -> resume edit.

Uses the existing vidMOS reel_engine.py. No model downloads, matting or image
synthesis. A supplied card must be explicitly approved and match the upright
source dimensions. Untagged colour is assumed SDR, never calibrated.
"""
from __future__ import annotations
import argparse
from fractions import Fraction
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import uuid


def engine_module():
    p=Path(__file__).with_name('reel_engine.py')
    if not p.is_file():raise ValueError('Existing vidMOS reel_engine.py is required beside this adapter')
    spec=importlib.util.spec_from_file_location('vidmos_reel_engine',p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def build(root:Path,source:str,freeze_frame:int,hold:float,card:str|None=None,card_approved:bool=False)->dict:
    engine=engine_module();root=root.resolve();external_card_supplied=bool(card)
    if not root.is_dir():raise ValueError('Existing project directory required')
    media=engine.local_file(root,source,engine.VIDEO_EXT);info=engine.pinfo(media);v=info['video']
    if not v:raise ValueError('Source has no video')
    w,h=engine.display_size(info)
    aspects={(9,16):'9:16',(16,9):'16:9',(1,1):'1:1',(4,5):'4:5'}
    g=math.gcd(w,h);aspect=aspects.get((w//g,h//g))
    if not aspect or w%2 or h%2 or w>2160:raise ValueError('Source shape unsupported; use an explicit normalized copy, never silently crop')
    try:fps=Fraction(v['r_frame_rate'])
    except (KeyError,ValueError,ZeroDivisionError):raise ValueError('Exact source frame rate unavailable')
    if fps not in {Fraction(x) for x in (24,25,30,50,60)}|{Fraction(x) for x in ('24000/1001','30000/1001','60000/1001')}:raise ValueError('Source FPS unsupported; explicit normalization required')
    if float(info['format'].get('duration',0))>60:raise ValueError('This freeze adapter is bounded to 60s source clips')
    if v.get('color_transfer') in ('smpte2084','arib-std-b67') or v.get('color_primaries') in ('bt2020','smpte432') or v.get('color_space') in ('bt2020nc','bt2020c'):raise ValueError('HDR/wide-gamut requires a verified colour-managed transform')
    # Real timestamp check rather than treating nominal fps as a CFR certificate.
    p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(media)],capture_output=True,text=True,timeout=90,check=True)
    frame_records=json.loads(p.stdout).get('frames',[])
    if not frame_records or any('best_effort_timestamp_time' not in f for f in frame_records):raise ValueError('Missing frame timestamp; explicit normalization required')
    timestamps=[float(f['best_effort_timestamp_time']) for f in frame_records]
    if any(not math.isfinite(t) for t in timestamps):raise ValueError('Invalid frame timestamp')
    if len(timestamps)<2:raise ValueError('No readable frame timestamps')
    step=float(1/fps)
    if any(abs((b-a)-step)>.0015 for a,b in zip(timestamps,timestamps[1:])):raise ValueError('Variable/discontinuous frame timing; normalize explicitly first')
    n=len(timestamps);min_frames=math.ceil(.14*float(fps))
    if type(freeze_frame) is not int or not min_frames<=freeze_frame<=n-min_frames:raise ValueError('Freeze must leave at least 0.14s on each side')
    if isinstance(hold,bool) or not math.isfinite(float(hold)) or not .2<=hold<=10:raise ValueError('Hold must be 0.2..10 seconds')
    hframes=int(math.floor(hold*float(fps)+.5));qhold=float(Fraction(hframes,1)/fps)
    if w*h*(n+hframes)>6_000_000_000:raise ValueError('Render pixel-work budget exceeded; use explicit smaller draft')
    token=uuid.uuid4().hex[:10]
    if card:
        if card_approved is not True:raise ValueError('Explicit approval required for a supplied card')
        card_path=engine.local_file(root,card,engine.IMAGE_EXT)
        if engine.display_size(engine.pinfo(card_path))!=(w,h):raise ValueError('Card shape/dimensions must match source; no automatic stretching')
    else:
        card=f'freeze-frame-{token}.png';card_path=root/card
        engine.run(['ffmpeg','-nostdin','-n','-v','error','-i',str(media),'-vf',f'fps={fps},select=eq(n\\,{freeze_frame})','-frames:v','1',str(card_path)])
    before=float(Fraction(freeze_frame,1)/fps);after=float(Fraction(n-freeze_frame,1)/fps)
    manifest={'schema_version':2,'width':w,'aspect_ratio':aspect,'fps':int(fps) if fps.denominator==1 else str(fps),'preset':'neutral','keep_source_audio':True,'normalize_audio':False,'segments':[
        {'source':source,'in':0,'duration':before,'fit':'contain','motion':'static'},
        {'source':card,'in':0,'duration':qhold,'fit':'contain','motion':'static'},
        {'source':source,'in':before,'duration':after,'fit':'contain','motion':'static'}
    ],'rights':{'scope':'private draft; verify source and card rights before release'}}
    # Existing renderer is the operational authority for colour, asset paths and budgets.
    engine.validate(manifest,root)
    path=root/f'freeze-plan-{token}.json'
    with path.open('x',encoding='utf-8') as f:json.dump(manifest,f,indent=2)
    audit={'manifest':str(path),'source_frame_count':n,'fps':str(fps),'freeze_source_frame':freeze_frame,'hold_frames':hframes,'expected_output_frames':n+hframes,'freeze_output_frame':freeze_frame,'release_output_frame':freeze_frame+hframes,'resume_source_frame':freeze_frame,'audio_policy':'source before/after; silence during inserted card','source_timing':'CFR_TIMESTAMPS_CHECKED','card_kind':'APPROVED_EXTERNAL' if external_card_supplied else 'SOURCE_FRAME','lossless_claim':False,'creative_acceptance':'NOT_REVIEWED'}
    path.with_suffix('.freeze.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    return audit


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('project',type=Path);p.add_argument('--source',required=True);p.add_argument('--frame',type=int,required=True);p.add_argument('--hold',type=float,default=1.5);p.add_argument('--card');p.add_argument('--approve-card',action='store_true');p.add_argument('--render',type=Path)
    a=p.parse_args();audit=build(a.project,a.source,a.frame,a.hold,a.card,a.approve_card)
    if a.render:
        engine=engine_module();mp=Path(audit['manifest']);cfg=engine.validate(engine.strict_json(mp.read_text()),mp.parent)
        receipt=engine.render(cfg,a.render)
        audit['output']=str(a.render);audit['receipt']=receipt
    print(json.dumps(audit,ensure_ascii=False,indent=2))

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,RuntimeError,subprocess.SubprocessError) as e:raise SystemExit(str(e))
