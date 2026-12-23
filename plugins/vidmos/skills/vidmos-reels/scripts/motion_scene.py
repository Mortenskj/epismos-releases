#!/usr/bin/env python3
"""vidMOS frame-seeked motion lane. Requires existing Playwright/Chromium/FFmpeg.
No package installation, uploads, generated coverage, retiming, or taste score.
The fixed HTML runtime is owned code; a project contains data, never executable JS.
"""
from __future__ import annotations
import argparse, base64, copy, hashlib, json, math, os, re, shutil, subprocess, tempfile, time, sys
from fractions import Fraction
from pathlib import Path
from typing import Any

RATES={str(n) for n in (24,25,30,50,60)}|{'24000/1001','30000/1001','60000/1001'}
TOP={'schema_version','source','start','duration','fps','size','camera','titles','audio','normalize_fps','allow_upscale','purpose','protected','shade'}

def number(x:Any,name:str)->float:
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):
        raise ValueError(f'{name}: finite number required')
    return float(x)

def keys(x:Any,allowed:set[str],name:str)->None:
    if not isinstance(x,dict) or set(x)-allowed:raise ValueError(f'{name}: unknown fields or not an object')

def rate(x:Any)->Fraction:
    if isinstance(x,bool) or str(x) not in RATES:raise ValueError('fps: supported exact rate required')
    return Fraction(str(x))

def round_up(x:Fraction)->int:return (2*x.numerator+x.denominator)//(2*x.denominator)

def rect(x:Any,name:str)->list[float]:
    if not isinstance(x,list) or len(x)!=4:raise ValueError(f'{name}: rectangle required')
    a,b,w,h=[number(v,name) for v in x]
    if min(a,b)<0 or min(w,h)<=0 or a+w>1+1e-9 or b+h>1+1e-9:raise ValueError(f'{name}: out of bounds')
    return [a,b,w,h]

def overlaps(a:list,b:list)->bool:
    return max(a[0],b[0])<min(a[0]+a[2],b[0]+b[2])-1e-9 and max(a[1],b[1])<min(a[1]+a[3],b[1]+b[3])-1e-9

def validate(data:dict)->dict:
    keys(data,TOP,'project');p=copy.deepcopy(data)
    if type(p.get('schema_version')) is not int or p['schema_version']!=1:raise ValueError('schema_version: 1 required')
    if not isinstance(p.get('source'),str) or not p['source']:raise ValueError('source required')
    if not isinstance(p.get('purpose'),str) or not p['purpose'].strip():raise ValueError('purpose required')
    f=rate(p.get('fps'));dur=number(p.get('duration'),'duration');start=number(p.get('start',0),'start')
    if not .2<=dur<=12 or start<0:raise ValueError('bounded positive interval required')
    wh=p.get('size')
    if not isinstance(wh,list) or len(wh)!=2 or any(type(i) is not int or i<64 or i>1920 or i%2 for i in wh):raise ValueError('size: two even dimensions, 64..1920')
    if math.prod(wh)>2073600:raise ValueError('output pixel cap exceeded')
    for k in ('normalize_fps','allow_upscale'):
        if k in p and type(p[k]) is not bool:raise ValueError(f'{k}: boolean required')
    cam=p.get('camera')
    if not isinstance(cam,list) or not 2<=len(cam)<=24:raise ValueError('camera: 2..24 keyframes required')
    last=-1.0
    for c in cam:
        keys(c,{'time','rect','ease'},'camera')
        t=number(c.get('time'),'camera.time');rect(c.get('rect'),'camera.rect')
        if t<=last or not 0<=t<=dur:raise ValueError('camera times must be strictly ordered and bounded')
        if c.get('ease','smooth') not in ('linear','smooth','ease-out'):raise ValueError('unsupported ease')
        last=t
    if cam[0]['time']!=0 or abs(cam[-1]['time']-dur)>1e-8:raise ValueError('camera must cover complete interval')
    if not 0<=number(p.get('shade',0),'shade')<=1:raise ValueError('shade: 0..1 required')
    titles=p.get('titles',[])
    if not isinstance(titles,list) or len(titles)>24:raise ValueError('titles: at most 24')
    ids=set()
    for t in titles:
        keys(t,{'id','text','start','end','box','font_size','weight','color','animation','enter','exit','purpose'},'title')
        tid=t.get('id');text=t.get('text')
        if not isinstance(tid,str) or not tid.strip() or tid in ids:raise ValueError('unique title id required')
        ids.add(tid)
        if not isinstance(text,str) or not text.strip() or len(text)>160 or any(ord(c)<32 and c!='\n' for c in text):raise ValueError('bounded title text required')
        a=number(t.get('start'),'title.start');b=number(t.get('end'),'title.end')
        if not 0<=a<b<=dur:raise ValueError('title interval outside film')
        box=rect(t.get('box'),'title.box')
        if not 8<=number(t.get('font_size'),'font_size')<=400:raise ValueError('font size out of bounds')
        if t.get('weight',800) not in (400,500,600,700,800,900):raise ValueError('unsupported weight')
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',t.get('color','#FFFFFF')):raise ValueError('hex color required')
        if t.get('animation','reveal') not in ('none','fade','reveal','slide'):raise ValueError('unsupported title animation')
        enter=number(t.get('enter',.3),'enter');exit=number(t.get('exit',.15),'exit')
        if min(enter,exit)<0 or enter+exit>b-a:raise ValueError('animation envelope exceeds interval')
        if not isinstance(t.get('purpose'),str) or not t['purpose'].strip():raise ValueError('title purpose required')
        for prev in titles:
            if prev is t:break
            if max(a,prev['start'])<min(b,prev['end']) and overlaps(box,prev['box']):raise ValueError('overlapping title boxes')
    protected=p.get('protected',[])
    if not isinstance(protected,list) or len(protected)>24:raise ValueError('protected regions cap')
    for q in protected:
        keys(q,{'start','end','box','reason'},'protected');rect(q.get('box'),'protected.box')
        a=number(q.get('start'),'protected.start');b=number(q.get('end'),'protected.end')
        if not 0<=a<b<=dur:raise ValueError('protected interval')
        for t in titles:
            if max(a,t['start'])<min(b,t['end']) and overlaps(q['box'],t['box']):raise ValueError('text intersects declared protected output area')
    audio=p.get('audio',{'mode':'source'})
    keys(audio,{'mode','file','offset','gain'},'audio')
    if audio.get('mode') not in ('source','mute','file'):raise ValueError('audio mode required')
    if audio['mode']=='file' and not isinstance(audio.get('file'),str):raise ValueError('audio file required')
    if not 0<=number(audio.get('gain',1),'gain')<=2 or number(audio.get('offset',0),'offset')<0:raise ValueError('invalid audio controls')
    p['audio']=audio;p['fps']=str(f);p['frames']=round_up(Fraction(str(dur))*f);p['start']=start;p['duration']=dur
    if not 1<=p['frames']<=720:raise ValueError('frame budget exceeded')
    return p

def load_json(path:Path)->dict:
    if path.stat().st_size>2_000_000:raise ValueError('JSON too large')
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError(f'duplicate key {k}')
            d[k]=v
        return d
    return json.loads(path.read_text(),object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))

def local_file(root:Path,value:str)->Path:
    p=Path(value)
    if p.is_absolute() or '..' in p.parts or '://' in value:raise ValueError('local relative file below project required')
    out=(root/p).resolve()
    if not out.is_relative_to(root.resolve()) or not out.is_file():raise ValueError('missing or escaping local file')
    return out

def run(cmd:list[str],timeout:int=90)->subprocess.CompletedProcess:
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=timeout)
    if r.returncode:raise RuntimeError(r.stderr[-3000:])
    return r

def probe(path:Path)->dict:
    return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]).stdout)

def media_plan(plan:dict,root:Path)->dict:
    source=local_file(root,plan['source']);info=probe(source);vs=[s for s in info['streams'] if s['codec_type']=='video']
    if len(vs)!=1:raise ValueError('exactly one video stream required')
    v=vs[0]
    if v.get('sample_aspect_ratio') not in (None,'N/A','1:1','0:1'):raise ValueError('normalize non-square pixels first')
    if v.get('color_transfer') in ('smpte2084','arib-std-b67') or v.get('color_primaries')=='bt2020':raise ValueError('managed HDR/wide-gamut transform required')
    w,h=v['width'],v['height'];rot=0
    for s in v.get('side_data_list',[]):rot=s.get('rotation',rot)
    if abs(round(rot))%180==90:w,h=h,w
    duration=float(v.get('duration',info['format'].get('duration',0)))
    if plan['start']+plan['duration']>duration+.001:raise ValueError('source interval exceeds media')
    source_rate=Fraction(v.get('avg_frame_rate','0/1'))
    if not plan.get('normalize_fps',False) and source_rate!=Fraction(plan['fps']):raise ValueError('explicit normalize_fps required for source-rate change')
    target=plan['size'][0]/plan['size'][1];scales=[]
    for k in plan['camera']:
        rw,rh=k['rect'][2]*w,k['rect'][3]*h
        if abs(rw/rh/target-1)>.002:raise ValueError('camera rectangle would distort aspect')
        scales.append(plan['size'][0]/rw)
    if max(scales)>1.5 and not plan.get('allow_upscale',False):raise ValueError('crop exceeds 1.5x upscale; explicit allow_upscale required')
    if plan['audio']['mode']=='file':local_file(root,plan['audio']['file'])
    return {'source':str(source),'info':info,'upright':[w,h],'source_rate':str(source_rate),'max_upscale':max(scales),'color_assumption':'tagged SDR' if v.get('color_primaries') else 'untagged; SDR assumed, not calibrated'}

def ease(u:float,kind:str='smooth')->float:
    u=max(0.,min(1.,u))
    if kind=='linear':return u
    if kind=='ease-out':return 1-(1-u)**3
    return u*u*u*(u*(u*6-15)+10)

def camera_at(keys_:list[dict],t:float)->list[float]:
    if t<=keys_[0]['time']:return list(keys_[0]['rect'])
    if t>=keys_[-1]['time']:return list(keys_[-1]['rect'])
    for a,b in zip(keys_,keys_[1:]):
        if a['time']<=t<=b['time']:
            p=ease((t-a['time'])/(b['time']-a['time']),b.get('ease','smooth'))
            return [x+(y-x)*p for x,y in zip(a['rect'],b['rect'])]
    raise ValueError('uncovered camera time')

def extraction_geometry(plan:dict,upright:list[int])->tuple[list[int],dict]:
    """Lossless pre-crop: monotone easing stays inside the keyframe crop envelope."""
    w,h=upright
    rs=[k['rect'] for k in plan['camera']]
    x=max(0,math.floor(min(r[0]*w for r in rs)));y=max(0,math.floor(min(r[1]*h for r in rs)))
    right=min(w,math.ceil(max((r[0]+r[2])*w for r in rs)));bottom=min(h,math.ceil(max((r[1]+r[3])*h for r in rs)))
    cw,ch=right-x,bottom-y
    out=copy.deepcopy(plan)
    for k in out['camera']:
        a,b,c,d=k['rect'];k['rect']=[(a*w-x)/cw,(b*h-y)/ch,c*w/cw,d*h/ch]
    return [x,y,cw,ch],out

def html_page(plan:dict)->str:
    template=Path(__file__).with_name('motion_runtime.html').read_text()
    payload=json.dumps(plan,ensure_ascii=True).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return template.replace('__VIDMOS_PLAN__',payload)

def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def render(project:Path,output:Path,chromium:str|None=None)->dict:
    from playwright.sync_api import sync_playwright
    project=project.resolve();root=project.parent;output=output.resolve()
    if output.exists() or output.with_suffix('.receipt.json').exists():raise FileExistsError('output/receipt already exists')
    started=time.monotonic()
    p=validate(load_json(project));m=media_plan(p,root);output.parent.mkdir(parents=True,exist_ok=True)
    browser_exe=chromium or next(filter(None,map(shutil.which,('chromium','chromium-browser','google-chrome','google-chrome-stable'))),None)
    if not browser_exe:
        # Playwright keeps its own browser outside PATH.
        with sync_playwright() as pw:own=Path(pw.chromium.executable_path)
        if own.is_file():browser_exe=str(own)
    if not browser_exe:raise RuntimeError('Chromium not found; no installation attempted. Pass --chromium PATH to an installed Chromium or Chrome, or let the user run: python -m playwright install chromium')
    # Snapshot data/bytes before execution. Input is owner-authored JSON, never arbitrary HTML.
    source_sha=sha(Path(m['source']));plan_sha=sha(project);layout=[]
    extraction_crop,view_plan=extraction_geometry(p,m['upright'])
    with tempfile.TemporaryDirectory(prefix='.vidmos-motion-',dir=output.parent) as tmp:
        work=Path(tmp);frames=work/'source-frames';frames.mkdir()
        if shutil.disk_usage(work).free<max(200_000_000,extraction_crop[2]*extraction_crop[3]*p['frames']*4):raise RuntimeError('insufficient temporary disk estimate')
        # Real source timestamps determine extraction; fps normalization is explicit in receipt.
        cmd=['ffmpeg','-v','error','-threads','2','-ss',str(p['start']),'-i',m['source'],'-t',str(p['duration']),'-an','-vf',f"crop={extraction_crop[2]}:{extraction_crop[3]}:{extraction_crop[0]}:{extraction_crop[1]}:exact=1,fps={p['fps']}:start_time=0",'-frames:v',str(p['frames']),'-c:v','png','-compression_level','1','-start_number','0',str(frames/'%06d.png')]
        run(cmd,timeout=180)
        paths=sorted(frames.glob('*.png'))
        if len(paths)!=p['frames']:raise ValueError(f'expected {p["frames"]} source samples, got {len(paths)}')
        page_html=html_page(view_plan);picture=work/'picture.mp4';errpath=work/'encode.log'
        with errpath.open('wb') as err:
            enc=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-f','image2pipe','-framerate',p['fps'],'-i','pipe:0','-an','-frames:v',str(p['frames']),'-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(picture)],stdin=subprocess.PIPE,stderr=err)
            try:
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(executable_path=browser_exe,headless=True,args=['--no-sandbox'])
                    browser_version=browser.version
                    context=browser.new_context(viewport={'width':p['size'][0],'height':p['size'][1]},device_scale_factor=1,service_workers='block')
                    blocked=[]
                    def handler(route):
                        blocked.append(route.request.url);route.abort()
                    context.route('**/*',handler);page=context.new_page();page.set_content(page_html);page.evaluate('document.fonts.ready');cdp=context.new_cdp_session(page)
                    for i in range(p['frames']):
                        if time.monotonic()-started>600:raise TimeoutError('local 600-second render budget exceeded')
                        if i%30==0:print(f'frame={i}/{p["frames"]} elapsed={time.monotonic()-started:.2f}',file=sys.stderr,flush=True)
                        image_data='data:image/png;base64,'+base64.b64encode(paths[i].read_bytes()).decode('ascii')
                        state=page.evaluate('(v)=>window.vidMOS.seek(v.frame,v.image)',{'frame':i,'image':image_data})
                        if state['frame']!=i:raise RuntimeError('frame-seek mismatch')
                        if state['overflow']:raise ValueError('rendered text overflow: '+','.join(state['overflow']))
                        if i in {0,p['frames']//4,p['frames']//2,3*p['frames']//4,p['frames']-1}:layout.append(state)
                        captured=cdp.send('Page.captureScreenshot',{'format':'png','optimizeForSpeed':True,'captureBeyondViewport':False})
                        enc.stdin.write(base64.b64decode(captured['data']))
                    if blocked:raise ValueError('unexpected browser network request')
                    browser.close()
                enc.stdin.close();enc.wait(timeout=60)
                if enc.returncode:raise RuntimeError(errpath.read_text()[-3000:])
            finally:
                if enc.poll() is None:enc.kill();enc.wait()
        movie=work/'final.mp4';aud=p['audio'];has_source_audio=any(s['codec_type']=='audio' for s in m['info']['streams'])
        if aud['mode']=='mute' or (aud['mode']=='source' and not has_source_audio):shutil.copyfile(picture,movie)
        else:
            f=local_file(root,aud['file']) if aud['mode']=='file' else Path(m['source'])
            offset=aud.get('offset',0)+(p['start'] if aud['mode']=='source' else 0)
            mix=['ffmpeg','-v','error','-i',str(picture),'-ss',str(offset),'-i',str(f),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f"volume={aud.get('gain',1)},apad",'-c:a','aac','-b:a','192k','-t',str(Fraction(p['frames'])/Fraction(p['fps'])),'-movflags','+faststart',str(movie)]
            run(mix)
        info=probe(movie);v=next(x for x in info['streams'] if x['codec_type']=='video')
        if int(v['nb_frames'])!=p['frames'] or Fraction(v['avg_frame_rate'])!=Fraction(p['fps']):raise RuntimeError('encoded frame count/rate differs')
        if [v['width'],v['height']]!=p['size']:raise RuntimeError('encoded dimensions differ')
        run(['ffmpeg','-v','error','-i',str(movie),'-f','null','-'],timeout=120)
        if sha(project)!=plan_sha or sha(Path(m['source']))!=source_sha:raise RuntimeError('source/plan changed during render')
        receipt={'status':'RENDERED_AND_DECODED','schema_version':1,'engine':'vidMOS motion lane 0.1','render_wall_seconds':round(time.monotonic()-started,3),'source_sha256':source_sha,'project_sha256':plan_sha,'output_sha256':sha(movie),'source_start':p['start'],'source_duration':p['duration'],'source_rate':m['source_rate'],'lossless_extraction_crop':extraction_crop,'sampling':'explicit fps normalization, no optical interpolation','fps':p['fps'],'frames':p['frames'],'size':p['size'],'duration':float(Fraction(p['frames'])/Fraction(p['fps'])),'max_crop_upscale':m['max_upscale'],'color':m['color_assumption'],'browser_version':browser_version,'sampled_layout':layout,'audio_mode':aud['mode'],'human_audio_review':'NOT_RUN','creative_acceptance':'NEEDS_OWNER_REVIEW','photosensitive_certification':'NOT_RUN'}
        os.link(movie,output)
        try:output.with_suffix('.receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
        except Exception:output.unlink();raise
    return receipt

def main():
    a=argparse.ArgumentParser();a.add_argument('project',type=Path);a.add_argument('--output',type=Path);a.add_argument('--validate-only',action='store_true');a.add_argument('--chromium');args=a.parse_args()
    try:
        if args.validate_only:
            p=validate(load_json(args.project));m=media_plan(p,args.project.resolve().parent);print(json.dumps({'valid':True,'frames':p['frames'],'upright':m['upright'],'max_upscale':m['max_upscale']}));return
        if not args.output:a.error('--output required')
        r=render(args.project,args.output,args.chromium);print(json.dumps({k:r[k] for k in ('status','frames','fps','size','duration','creative_acceptance')}))
    except Exception as ex:a.exit(1,f'{type(ex).__name__}: {ex}\n')
if __name__=='__main__':main()
