#!/usr/bin/env python3
"""Compile explicit source-bound cues into output-frame timing. No ASR or media execution.

Source-inspired, original vidMOS implementation. Validates declarations, not intent,
source truth, dependency installation, artistic quality, or human approval.
"""
from __future__ import annotations
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
from typing import Any

FPS = {Fraction(x) for x in (24,25,30,50,60)} | {Fraction(x) for x in ('24000/1001','30000/1001','60000/1001')}
CAPS = {
    'caption': [], 'title': [], 'freeze_card': ['approved_card'],
    'behind_subject': ['reviewed_matte'],
    'vanish': ['reviewed_matte','clean_plate'],
    'tracked_callout': ['reviewed_track'],
    'product_3d': ['approved_3d_asset','threejs_renderer'],
    'exploded_view': ['approved_3d_asset','component_geometry','threejs_renderer'],
    'floating_screens': ['reviewed_matte','screen_assets','threejs_renderer'],
    'route_map': ['verified_route','licensed_map_data','motion_renderer'],
    'collage': ['reviewed_matte','motion_renderer'],
    'messages': ['approved_copy','motion_renderer'],
    'generated_insert': ['usable_reference','generation_authorized','generation_tool'],
}

def strict_json(path: Path) -> dict:
    if path.stat().st_size > 2_000_000: raise ValueError('Plan exceeds 2 MB')
    def pairs(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError('Duplicate JSON key: '+k)
            d[k]=v
        return d
    def const(x): raise ValueError('Non-finite JSON: '+x)
    data=json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=const)
    if not isinstance(data,dict):raise ValueError('Plan must be an object')
    return data

def frac(value: Any, label: str, lo=0, hi=600) -> Fraction:
    if isinstance(value,bool):raise ValueError(label+' must be numeric, not boolean')
    try: x=Fraction(str(value))
    except (ValueError,ZeroDivisionError,TypeError):raise ValueError(label+' must be finite numeric')
    if not Fraction(str(lo)) <= x <= Fraction(str(hi)):raise ValueError(label+' outside bounds')
    return x

def round_frame(x: Fraction) -> int:
    """Nonnegative half-up quantization, no Python banker's rounding."""
    return (2*x.numerator+x.denominator)//(2*x.denominator)

def bounds(keys,allowed,label):
    extra=set(keys)-set(allowed)
    if extra:raise ValueError(label+' unknown fields: '+','.join(sorted(extra)))

def rect(x,label):
    if not isinstance(x,list) or len(x)!=4:raise ValueError(label+' must be [x,y,w,h]')
    vals=[frac(v,label,0,1) for v in x]
    if vals[2]<=0 or vals[3]<=0 or vals[0]+vals[2]>1 or vals[1]+vals[3]>1:raise ValueError(label+' outside normalized frame')
    return [float(v) for v in vals]

def overlap(a,b):
    return a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]

def normalize_words(payload: dict) -> list[dict]:
    """Accept a top-level words array or Whisper-style segments[].words.
    Segment-only captions cannot be promoted to exact word timestamps.
    """
    if not isinstance(payload,dict):raise ValueError('Transcript must be an object')
    if 'words' in payload:words=payload['words']
    else:
        segments=payload.get('segments')
        if not isinstance(segments,list) or not segments or any(not isinstance(s,dict) or not isinstance(s.get('words'),list) for s in segments):
            raise ValueError('Actual word-level timestamps required; segment timestamps are not word timings')
        words=[w for s in segments for w in s['words']]
    if not isinstance(words,list) or len(words)>5000:raise ValueError('Invalid word count')
    result=[];ids=set()
    for i,w in enumerate(words):
        if not isinstance(w,dict):raise ValueError('Word must be object')
        start,end=frac(w.get('start'),'word start'),frac(w.get('end'),'word end')
        text=w.get('text',w.get('word'))
        if not isinstance(text,str) or not text.strip() or len(text)>200:raise ValueError('Invalid word text')
        if end<=start:raise ValueError('Word duration must be positive')
        ident=w.get('id',f'w{i:04d}')
        if not isinstance(ident,str) or not ident or ident in ids:raise ValueError('Duplicate/invalid word id')
        ids.add(ident);result.append({'id':ident,'text':text.strip(),'start':float(start),'end':float(end)})
    return result

def compile_plan(plan: dict) -> dict:
    if not isinstance(plan,dict):raise ValueError('Plan must be object')
    bounds(plan,{'schema_version','kind','fps','source_duration','segments','words','events','cues','capabilities','safe_zone','exclusions','source'},'plan')
    if type(plan.get('schema_version')) is not int or plan['schema_version']!=1:raise ValueError('schema_version must be integer 1')
    kind=plan.get('kind')
    if kind not in {'speech','action','product','mixed'}:raise ValueError('Choose speech/action/product/mixed')
    raw_fps=plan.get('fps',30)
    if not (type(raw_fps) is int or isinstance(raw_fps,str)):raise ValueError('FPS must be integer or exact rational string')
    fps=frac(raw_fps,'fps',1,120)
    if fps not in FPS:raise ValueError('Unsupported exact fps')
    duration=frac(plan.get('source_duration'),'source_duration',0.01,600)
    segs=plan.get('segments')
    if not isinstance(segs,list) or not 1<=len(segs)<=48:raise ValueError('Supply 1..48 segments')
    mapped=[];seen=set();cursor=0
    for s in segs:
        if not isinstance(s,dict):raise ValueError('Segment must be object')
        bounds(s,{'id','in','out','speed'},'segment')
        ident=s.get('id')
        if not isinstance(ident,str) or not ident or ident in seen:raise ValueError('Unique segment id required')
        seen.add(ident)
        a,b=frac(s.get('in'),'segment in'),frac(s.get('out'),'segment out')
        speed=frac(s.get('speed',1),'speed',0.3,4)
        if b<=a or b>duration:raise ValueError('Segment outside source')
        n=round_frame((b-a)/speed*fps)
        if n<1:raise ValueError('Segment shorter than output frame')
        mapped.append({'id':ident,'a':a,'b':b,'speed':speed,'start':cursor,'end':cursor+n});cursor+=n
    words=normalize_words({'words':plan.get('words',[])})
    if any(frac(w['end'],'word end')>duration for w in words):raise ValueError('Word outside source duration')
    wd={w['id']:w for w in words}
    events=plan.get('events',[])
    if not isinstance(events,list) or len(events)>1000:raise ValueError('Invalid events')
    ed={}
    for e in events:
        if not isinstance(e,dict):raise ValueError('Event must be object')
        bounds(e,{'id','time','label','evidence'},'event')
        ident=e.get('id');t=frac(e.get('time'),'event time')
        if not isinstance(ident,str) or not ident or ident in ed or t>duration:raise ValueError('Invalid/duplicate event')
        if not isinstance(e.get('evidence'),str) or not e['evidence'].strip():raise ValueError('Event evidence required')
        ed[ident]={'time':t,'label':e.get('label',ident),'evidence':e['evidence']}
    caps=plan.get('capabilities',{})
    if not isinstance(caps,dict):raise ValueError('Capabilities must be object')
    for key,cap in caps.items():
        if not isinstance(cap,dict) or type(cap.get('available')) is not bool or not isinstance(cap.get('evidence'),str) or not cap['evidence'].strip():raise ValueError('Capability needs boolean availability and evidence: '+key)
    safe=rect(plan.get('safe_zone',[0.06,0.1,0.84,0.7]),'safe zone')
    cues=plan.get('cues',[])
    if not isinstance(cues,list) or len(cues)>500:raise ValueError('Invalid cues')
    output=[];cids=set();warnings=[]
    for cue in cues:
        if not isinstance(cue,dict):raise ValueError('Cue must be object')
        bounds(cue,{'id','anchor','duration','effect','text','purpose','box','claim_scope'},'cue')
        ident=cue.get('id')
        if not isinstance(ident,str) or not ident or ident in cids:raise ValueError('Unique cue id required')
        cids.add(ident)
        effect=cue.get('effect')
        if effect not in CAPS:raise ValueError('Unknown effect; cannot silently substitute')
        if not isinstance(cue.get('purpose'),str) or not cue['purpose'].strip():raise ValueError('Cue needs a story purpose')
        anchor=cue.get('anchor',{})
        if not isinstance(anchor,dict):raise ValueError('Anchor must be object')
        bounds(anchor,{'kind','id','segment','edge','time','evidence'},'anchor')
        ak=anchor.get('kind')
        if ak=='word':
            if anchor.get('id') not in wd:raise ValueError('Word anchor missing')
            w=wd[anchor['id']];edge=anchor.get('edge','start')
            if edge not in {'start','end'}:raise ValueError('Bad word edge')
            source_t=frac(w[edge],'word anchor');a,b=frac(w['start'],'word start'),frac(w['end'],'word end')
            candidates=[s for s in mapped if s['a']<=a and b<=s['b']]
            if not candidates:raise ValueError('Word removed or split by edit')
        elif ak=='event':
            if anchor.get('id') not in ed:raise ValueError('Event anchor missing')
            source_t=ed[anchor['id']]['time'];candidates=[s for s in mapped if s['a']<=source_t<s['b']]
        elif ak in {'beat','output'}:
            if not isinstance(anchor.get('evidence'),str) or not anchor['evidence'].strip():raise ValueError('Output/beat anchor evidence required')
            frame=round_frame(frac(anchor.get('time'),'output anchor')*fps);candidates=None
        else:raise ValueError('Unknown cue anchor')
        if candidates is not None:
            if 'segment' in anchor:candidates=[s for s in candidates if s['id']==anchor['segment']]
            if len(candidates)!=1:raise ValueError('Anchor missing or ambiguous; select a segment for replay')
            s=candidates[0];frame=s['start']+round_frame((source_t-s['a'])/s['speed']*fps)
        n=max(1,round_frame(frac(cue.get('duration'),'cue duration',0.02,30)*fps))
        if frame<0 or frame+n>cursor:raise ValueError('Cue extends past edit')
        text=cue.get('text','')
        if not isinstance(text,str) or len(text)>400:raise ValueError('Cue text invalid')
        if effect in {'caption','title'} and not text.strip():raise ValueError('Text cue needs text')
        box=rect(cue.get('box',[.1,.15,.7,.1]),'cue box')
        if box[0]<safe[0]-1e-8 or box[1]<safe[1]-1e-8 or box[0]+box[2]>safe[0]+safe[2]+1e-8 or box[1]+box[3]>safe[1]+safe[3]+1e-8:raise ValueError('Cue outside declared safe zone')
        missing=[k for k in CAPS[effect] if caps.get(k,{}).get('available') is not True]
        status='READY_FOR_LOCAL_TEXT_RENDER' if not missing and effect in {'caption','title'} else ('BLOCKED_DEPENDENCY' if missing else 'REQUIRES_BACKEND_EXECUTION')
        if effect=='generated_insert' and cue.get('claim_scope')=='documentary_proof':raise ValueError('Generated insert cannot be documentary proof')
        if effect in {'caption','title'} and float(n/fps)<max(.55,len(text.split())*.22):warnings.append({'cue':ident,'warning':'READ_TIME_REVIEW','basis':'local heuristic, not platform rule'})
        output.append({'id':ident,'start_frame':frame,'end_frame':frame+n,'start':float(frame/fps),'end':float((frame+n)/fps),'effect':effect,'text':text,'purpose':cue['purpose'],'box':box,'status':status,'missing':missing,'claim_scope':cue.get('claim_scope','unclassified')})
    for i,a in enumerate(output):
        for b in output[i+1:]:
            if a['start_frame']<b['end_frame'] and b['start_frame']<a['end_frame'] and overlap(a['box'],b['box']):raise ValueError('Overlapping simultaneous cue boxes: '+a['id']+' / '+b['id'])
    exclusions=plan.get('exclusions',[])
    if not isinstance(exclusions,list) or len(exclusions)>200:raise ValueError('Invalid exclusions')
    for ex in exclusions:
        if not isinstance(ex,dict):raise ValueError('Exclusion must be object')
        er=rect(ex.get('box'),'exclusion box');a=frac(ex.get('start'),'exclusion start');b=frac(ex.get('end'),'exclusion end')
        if b<=a or b>Fraction(cursor,1)/fps:raise ValueError('Invalid exclusion interval')
        for cue in output:
            if cue['start']<float(b) and float(a)<cue['end'] and overlap(er,cue['box']):raise ValueError('Cue intersects protected subject area: '+cue['id'])
    return {'schema_version':1,'kind':kind,'fps':str(fps),'total_frames':cursor,'duration':float(cursor/fps),'source_map':[{'id':s['id'],'in':float(s['a']),'out':float(s['b']),'speed':float(s['speed']),'start_frame':s['start'],'end_frame':s['end']} for s in mapped],'cues':output,'warnings':warnings,'verification':'DECLARATION_VALIDATED; source truth, intent, masks, sound and creative quality are not certified'}

def to_reels(plan,compiled,source,width=360,aspect='9:16'):
    """Subset bridge: only existing renderer operations, no pretend VFX."""
    if not isinstance(source,str) or not source or Path(source).is_absolute() or '..' in Path(source).parts or ':' in source:raise ValueError('Relative local source path required')
    if any(x['effect'] not in {'caption','title'} for x in compiled['cues']):raise ValueError('Non-text effects require another backend; no silent downgrade')
    fps=Fraction(compiled['fps']);r={'schema_version':2,'aspect_ratio':aspect,'width':width,'fps':int(fps) if fps.denominator==1 else str(fps),'preset':'neutral','keep_source_audio':True,'normalize_audio':False,'segments':[],'titles':[],'captions':[],'safe_zone':plan.get('safe_zone',[.06,.1,.84,.7])}
    for s in compiled['source_map']:
        r['segments'].append({'source':source,'in':s['in'],'duration':float(Fraction(s['end_frame']-s['start_frame'],1)/fps),'speed':s['speed'],'motion':'static','fit':'contain'})
    for x in compiled['cues']:
        key='captions' if x['effect']=='caption' else 'titles'
        r[key].append({'start':x['start'],'end':x['end'],'text':x['text'],'style':'caption' if key=='captions' else 'minimal','box':x['box']})
    return r

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--reels-source');p.add_argument('--width',type=int,default=360);p.add_argument('--aspect',default='9:16')
    a=p.parse_args();plan=strict_json(a.plan);out=compile_plan(plan)
    if a.reels_source:out=to_reels(plan,out,a.reels_source,a.width,a.aspect)
    with a.output.open('x',encoding='utf-8') as f:json.dump(out,f,ensure_ascii=False,indent=2)

if __name__=='__main__':
    try: main()
    except (ValueError,OSError) as e:raise SystemExit(str(e))
