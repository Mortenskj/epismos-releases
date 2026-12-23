#!/usr/bin/env python3
"""vidMOS deterministic Instagram Reel renderer (FFmpeg 6+/7+).

Consumes local, user-supplied assets only. No remote uploads or publishing.
No generative identity alterations. Standard library + FFmpeg required.
"""
import argparse
import array
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import re
from fractions import Fraction

MAX_SEGMENTS = 48
MAX_DURATION = 180.0
PRESETS = ('neutral', 'raw-power', 'premium', 'clean')
VIDEO_EXT = {'.mp4', '.mov', '.mkv', '.m4v', '.webm'}
IMAGE_EXT = {'.png', '.jpg', '.jpeg', '.webp'}
AUDIO_EXT = {'.mp3', '.wav', '.aac', '.m4a', '.flac', '.ogg'}


def strict_json(text):
    if len(text.encode('utf-8'))>2_000_000:raise ValueError('JSON exceeds 2 MB')
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('Duplicate JSON key: '+k)
            d[k]=v
        return d
    def constant(x):raise ValueError('Non-finite JSON number: '+x)
    return json.loads(text,object_pairs_hook=pairs,parse_constant=constant)

def fail(message):
    raise ValueError(message)


def run(command, *, capture=False, cwd=None):
    if command[0]=='ffmpeg':
        command=command[:1]+['-threads','2','-filter_threads','2','-filter_complex_threads','2']+command[1:]
    result = subprocess.run(command, capture_output=True, text=True, timeout=180, cwd=cwd)
    if result.returncode:
        err = (result.stderr or result.stdout or '')[-2600:]
        raise RuntimeError(f"Command failed ({command[0]}): {err}")
    return result.stdout if capture else None


def probe(path):
    return json.loads(run(['ffprobe', '-v', 'error', '-show_format', '-show_streams',
                           '-of', 'json', str(path)], capture=True))


def pinfo(path):
    data = probe(path)
    video = next((s for s in data.get('streams', []) if s['codec_type'] == 'video'), None)
    audio = next((s for s in data.get('streams', []) if s['codec_type'] == 'audio'), None)
    return {'video': video, 'audio': audio, 'format': data.get('format', {})}


def local_file(root, value, allowed):
    if not isinstance(value, str) or not value or Path(value).is_absolute() or ':' in value or '\x00' in value or value.startswith(('http:', 'https:', 'file:', '~')):
        fail('Inputs must be local relative media paths (no URLs or home expansion)')
    root = root.resolve()
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        fail('Input escapes the manifest directory')
    if not path.is_file() or path.suffix.lower() not in allowed:
        fail(f'Missing or unsupported local asset: {value}')
    return path


def number(value, lo, hi, name):
    if isinstance(value, bool):
        fail(f'{name} must be numeric')
    try:
        v = float(value)
    except (TypeError, ValueError):
        fail(f'{name} must be numeric')
    if not math.isfinite(v) or not lo <= v <= hi:
        fail(f'{name} outside permitted range {lo}..{hi}')
    return v


def validate(manifest, root):
    cache={}
    def info(path):
        key=str(path.resolve())
        if key not in cache:cache[key]=pinfo(path)
        return cache[key]
    if not isinstance(manifest, dict):
        fail('Manifest must be an object')
    if type(manifest.get('schema_version')) is not int or manifest['schema_version'] not in (1,2):
        fail('schema_version must be integer 1 or 2')
    allowed={'schema_version','width','fps','preset','segments','titles','captions','music','voice','music_gain','voice_gain','source_gain','keep_source_audio','rights','safe_zone','overlay_exclusions','font_file','music_loop','music_offset','voice_delay','duck_music','normalize_audio','target_lufs','color_policy','aspect_ratio'}
    if set(manifest)-allowed: fail('Unsupported manifest options: '+', '.join(sorted(set(manifest)-allowed)))
    width=manifest.get('width',1080)
    if type(width) is not int: fail('width must be an exact integer')
    number(width,180,2160,'width')
    aspect=manifest.get('aspect_ratio','9:16')
    ratios={'9:16':(9,16),'16:9':(16,9),'1:1':(1,1),'4:5':(4,5)}
    if aspect not in ratios:fail('Unsupported aspect_ratio')
    rw,rh=ratios[aspect];height=width*rh//rw
    if width*rh!=height*rw or width%2 or height%2:fail('Width must yield exact aspect ratio and even dimensions; choose a compatible width')
    fps=manifest.get('fps',30)
    if not ((type(fps) is int and fps in (24,25,30,50,60)) or (isinstance(fps,str) and fps in ('24000/1001','30000/1001','60000/1001'))):
        fail('Use exact supported FPS: integer 24/25/30/50/60 or rational NTSC string')
    if manifest.get('color_policy','sdr_only')!='sdr_only':fail('Local engine supports sdr_only; use a color-managed backend for transforms')
    preset = manifest.get('preset', 'neutral' if manifest['schema_version']==2 else 'raw-power')
    if preset not in PRESETS:
        fail('Unknown preset')
    segments = manifest.get('segments')
    if not isinstance(segments, list) or not 1 <= len(segments) <= MAX_SEGMENTS:
        fail('Supply 1..48 segments')
    checked = []
    total = 0.
    requested_total=0.
    rate=float(Fraction(str(fps)))
    for i, s in enumerate(segments):
        if not isinstance(s, dict):
            fail(f'segment {i} must be an object')
        if set(s)-{'source','in','duration','speed','focus','motion','impact','crop','fit','protected_regions'}: fail('Unsupported segment option')
        if 'impact' in s and type(s['impact']) is not bool: fail('impact must be boolean')
        path = local_file(root, s.get('source'), VIDEO_EXT | IMAGE_EXT)
        start = number(s.get('in', 0), 0, MAX_DURATION * 3, 'in')
        requested_duration=number(s.get('duration'),0.14,45,'duration')
        frames=max(1,int(math.floor(requested_duration*rate+0.5)))
        duration=frames/rate
        requested_total+=requested_duration
        speed = number(s.get('speed', 1), 0.3, 4., 'speed')
        focus = s.get('focus', [0.5, 0.5])
        if not isinstance(focus, list) or len(focus) != 2:
            fail('focus must be [x, y]')
        fx, fy = [number(f, 0., 1., 'focus') for f in focus]
        motion = s.get('motion', 'static')
        if motion not in ('static', 'push', 'pull', 'pan-left', 'pan-right'):
            fail('Invalid camera motion')
        is_image = path.suffix.lower() in IMAGE_EXT
        if is_image and start:
            fail('Image start/in must be 0')
        if not is_image:
            data = info(path)
            if not data['video']:
                fail(f'No video stream in segment {i}')
            source_duration = float(data['format'].get('duration') or 0)
            if source_duration and start + duration * speed > source_duration + 0.09:
                fail(f'Segment {i} extends past source media')
        data=info(path) if is_image else data
        geometry=check_geometry(s,data,cfg_size=(width,height))
        source_meta=info(path)['video'] or {}
        transfer=source_meta.get('color_transfer','unknown');primaries=source_meta.get('color_primaries','unknown')
        if transfer in ('smpte2084','arib-std-b67') or primaries in ('bt2020','smpte432') or source_meta.get('color_space') in ('bt2020nc','bt2020c'):fail('HDR or wide-gamut input needs a verified color-managed transform before this SDR renderer')
        color_status='TAGGED_SDR_NOT_CALIBRATED' if transfer not in ('unknown','unspecified') else 'UNTAGGED_ASSUMED_SDR_REVIEW_REQUIRED'
        checked.append({'color_status':color_status,'source_color':{'transfer':transfer,'primaries':primaries},'path': path, 'in': start, 'duration': duration, 'requested_duration':requested_duration,'frames':frames,
                        'speed': speed, 'focus': (fx, fy), 'motion': motion,
                        'impact': bool(s.get('impact', False)), 'image': is_image,
                        'has_audio': False if is_image else bool(data['audio']), **geometry})
        total += duration
    if total > MAX_DURATION:
        fail('Total output too long for this short-form renderer')
    if width*height*sum(x['frames'] for x in checked)>6_000_000_000:fail('Local pixel-work budget exceeded; use a smaller preview or a scoped render backend')
    if not isinstance(manifest.get('rights',{}),dict):fail('rights must be an object')
    cues = []
    for kind in ('titles', 'captions'):
        lst = manifest.get(kind, [])
        if not isinstance(lst, list) or len(lst) > 80:
            fail(f'{kind} must be a list up to 80 cues')
        for j, c in enumerate(lst):
            if not isinstance(c, dict) or not isinstance(c.get('text'), str):
                fail(f'{kind}[{j}] requires text')
            s = number(c.get('start'), 0, total, 'cue start')
            e = number(c.get('end'), 0, total + .03, 'cue end')
            if e <= s or len(c['text']) > 170 or '\n' in c['text'] and c['text'].count('\n') > 2:
                fail('Invalid cue duration/text')
            style = c.get('style', 'impact' if kind == 'titles' else 'caption')
            if style not in ('impact', 'minimal', 'caption'):
                fail('Unknown cue style')
            if any(ch in c['text'] for ch in ('{','}','\\')) or any(ord(ch)<32 and ch not in ('\n','\t') for ch in c['text']): fail('Unsupported cue control syntax; use plain text or a graphics backend')
            if set(c)-{'start','end','text','style','box','font_size'}: fail('Unsupported cue option')
            cues.append({'start': s, 'end': e, 'text': c['text'], 'style': style, **{k:c[k] for k in ('box','font_size') if k in c}})
    font_path, font_name=resolve_font(root,manifest) if cues else (None,'DejaVu Sans')
    cues=layout_cues(cues,manifest,width,height,font_path) if cues else []
    music = local_file(root, manifest['music'], AUDIO_EXT) if manifest.get('music') else None
    voice = local_file(root, manifest['voice'], AUDIO_EXT) if manifest.get('voice') else None
    if music and not info(music)['audio']:
        fail('Music file contains no audio')
    if voice and not info(voice)['audio']:
        fail('Voice file contains no audio')
    if 'keep_source_audio' in manifest and type(manifest['keep_source_audio']) is not bool: fail('keep_source_audio must be boolean')
    for key in ('music_loop','duck_music','normalize_audio'):
        if key in manifest and type(manifest[key]) is not bool:fail(key+' must be boolean')
    if music and float(manifest.get('music_offset',0))>=float(info(music)['format'].get('duration') or 0):fail('music_offset is outside source duration')
    if manifest.get('duck_music') and not (music and voice):fail('Ducking requires music and voice')
    audio_options={'music_loop':manifest.get('music_loop',manifest['schema_version']==1),
                   'music_offset':number(manifest.get('music_offset',0),0,3600,'music_offset'),
                   'voice_delay':number(manifest.get('voice_delay',0),0,total,'voice_delay'),
                   'duck_music':manifest.get('duck_music',False),
                   'normalize_audio':manifest.get('normalize_audio',manifest['schema_version']==1),
                   'target_lufs':number(manifest.get('target_lufs',-16),-30,-9,'target_lufs')}
    return {'schema_version': manifest['schema_version'], 'width': width, 'height': height, 'aspect_ratio':aspect,'fps': fps, 'preset': preset,
            'segments': checked, 'total': total, 'requested_total':requested_total, 'cues': cues,
            'music': music, 'voice': voice, 'font_path':font_path,'font_name':font_name,
            'music_gain': number(manifest.get('music_gain', .55), 0, 2, 'music_gain'),
            'voice_gain': number(manifest.get('voice_gain', 1), 0, 2, 'voice_gain'),
            'source_gain': number(manifest.get('source_gain', 1 if manifest['schema_version']==2 else .4), 0, 2, 'source_gain'),
            'keep_source_audio': manifest.get('keep_source_audio', False) is True,
            'metadata_probe_count':len(cache),'rights': manifest.get('rights', {}), **audio_options}


def rect(v,name):
    if not isinstance(v,list) or len(v)!=4:fail(name+' must be [x,y,width,height]')
    x,y,w,h=[number(x,0,1,name) for x in v]
    if w<=0 or h<=0 or x+w>1.000001 or y+h>1.000001:fail(name+' outside normalized source')
    return [x,y,w,h]
def display_size(data):
    v=data.get('video') or {};w,h=v.get('width'),v.get('height')
    if type(w) is not int or type(h) is not int or min(w,h)<2:fail('Invalid decoded dimensions')
    sar=v.get('sample_aspect_ratio','1:1')
    if sar not in ('1:1','0:1',None,'N/A'):
        try:sar_value=Fraction(sar.replace(':','/'))
        except (ValueError,ZeroDivisionError):fail('Invalid source pixel aspect ratio')
        if sar_value!=1:fail('Non-square pixel aspect ratio requires normalization before cropping')
    rot=next((x.get('rotation',0) for x in v.get('side_data_list',[]) if 'rotation' in x),v.get('tags',{}).get('rotate',0))
    rot=float(rot)
    if abs(rot/90-round(rot/90))>0.001:fail('Non-right-angle display rotation requires normalization first')
    return (h,w) if round(rot/90)%2 else (w,h)
def check_geometry(s,data,cfg_size):
    sw,sh=display_size(data);outw,outh=cfg_size
    c=rect(s.get('crop',[0,0,1,1]),'crop');x,y,w,h=c
    xp=int(x*sw)//2*2;yp=int(y*sh)//2*2
    wp=max(2,min(sw-xp,int(w*sw)//2*2));hp=max(2,min(sh-yp,int(h*sh)//2*2))
    actual=[xp/sw,yp/sh,wp/sw,hp/sh]
    fit=s.get('fit','cover')
    if fit not in ('cover','contain'):fail('fit must be cover or contain')
    motion=s.get('motion','static')
    if fit=='contain' and motion!='static':fail('Moving contain requires a separate reviewed composition')
    boxes=s.get('protected_regions',[])
    if not isinstance(boxes,list) or len(boxes)>32:fail('protected_regions must be a bounded array')
    if boxes and motion!='static':fail('Moving protected crop needs tracking review; use a static proof frame')
    view=actual[:]
    if fit=='cover':
        scale=max(outw/wp,outh/hp);vw=outw/scale/sw;vh=outh/scale/sh;fx,fy=s.get('focus',[.5,.5])
        view=[actual[0]+(actual[2]-vw)*fx,actual[1]+(actual[3]-vh)*fy,vw,vh]
    for b in boxes:
        bx,by,bw,bh=rect(b,'protected region')
        if bx<view[0]-1e-6 or by<view[1]-1e-6 or bx+bw>view[0]+view[2]+1e-6 or by+bh>view[1]+view[3]+1e-6:
            fail('Output crop excludes a declared protected region')
    return {'crop_px':[xp,yp,wp,hp],'fit':fit,'protected_regions':boxes,'source_dimensions':[sw,sh],'visible_source_rect':view}

def overlaps(a,b):
    return a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]
def inside(a,b):
    return a[0]>=b[0]-1e-6 and a[1]>=b[1]-1e-6 and a[0]+a[2]<=b[0]+b[2]+1e-6 and a[1]+a[3]<=b[1]+b[3]+1e-6
def resolve_font(root,manifest):
    try:from PIL import ImageFont
    except ImportError:fail('Pillow required for measured typography; do not silently skip layout checks')
    if manifest.get('font_file'):p=local_file(root,manifest['font_file'],{'.ttf','.otf'})
    elif shutil.which('fc-match'):
        p=Path(run(['fc-match','-f','%{file}','DejaVu Sans'],capture=True).strip())
    else:fail('Supply a local font_file or install a supported font-discovery runtime explicitly')
    if not p.is_file():fail('Font is unavailable')
    name=ImageFont.truetype(str(p),24).getname()[0]
    if any(c in name for c in ',\n\r{}'):fail('Unsupported font family syntax')
    return p,name

def layout_cues(cues,manifest,w,h,font_path):
    from PIL import ImageFont
    safe=rect(manifest.get('safe_zone',[0,0,1,1]),'safe_zone')
    exclusions=manifest.get('overlay_exclusions',[])
    if not isinstance(exclusions,list) or len(exclusions)>80:fail('Invalid overlay_exclusions')
    for ex in exclusions:
        if not isinstance(ex,dict):fail('Invalid exclusion')
        rect(ex.get('box'),'exclusion box')
        if not (type(ex.get('start')) in (int,float) and type(ex.get('end')) in (int,float) and math.isfinite(ex['start']) and math.isfinite(ex['end']) and 0<=ex['start']<ex['end']):fail('Invalid exclusion time')
    for c in cues:
        if manifest['schema_version']==2 and 'box' not in c:fail('schema 2 text requires an intentional output-space box')
        default=[.06,.33,.88,.14] if c['style']!='caption' else [.06,.52,.88,.14]
        box=rect(c.get('box',default),'cue box')
        if not inside(box,safe):fail('Cue box exceeds declared safe zone')
        for ex in exclusions:
            if c['start']<ex['end'] and ex['start']<c['end'] and overlaps(box,ex['box']):fail('Cue overlaps a protected output region')
        requested=number(c.get('font_size',83 if c['style']=='impact' else 58 if c['style']=='caption' else 64),22,180,'font_size')
        size=max(8,int(requested*w/1080));minimum=max(8,int(22*w/1080))
        scale=1.13 if c['style']=='impact' else 1
        maxwidth=max(1,box[2]*w/scale-8);maxheight=box[3]*h/scale-4
        fitted=None
        for fs in range(size,minimum-1,-1):
            font=ImageFont.truetype(str(font_path),fs);lines=[]
            for paragraph in c['text'].split('\n'):
                current=''
                for word in paragraph.split():
                    trial=(current+' '+word).strip()
                    if current and font.getlength(trial)>maxwidth:lines.append(current);current=word
                    else:current=trial
                if current:lines.append(current)
            if lines and len(lines)<=3 and all(font.getlength(line)<=maxwidth for line in lines) and len(lines)*fs*1.3<=maxheight:
                fitted=(fs,lines);break
        if fitted is None:fail('Text does not fit declared box at readable minimum; shorten or recompose')
        c.update(box=box,font_size_px=fitted[0],display_text='\n'.join(fitted[1]),position_px=[round((box[0]+box[2]/2)*w),round((box[1]+box[3]/2)*h)],layout_check='FONT_METRICS_ONLY_RENDER_REVIEW_REQUIRED',characters_per_second=round(len(c['text'])/(c['end']-c['start']),1))
    for i,a in enumerate(cues):
        for b in cues[i+1:]:
            if a['start']<b['end'] and b['start']<a['end'] and overlaps(a['box'],b['box']):fail('Simultaneous text boxes collide')
    return cues

def image_filter(seg, cfg):
    w, h, fps = cfg['width'], cfg['height'], cfg['fps']
    fx, fy = seg['focus']
    motion = seg['motion']
    # The reference is always the original asset: no face generation/replacement.
    if seg.get('fit')=='contain':
        chain=f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black"
    elif motion in ('push', 'pull'):
        # zoompan moves actual source pixels, not synthesized subject geometry.
        progress=f"min(1,max(0,on/{max(1,seg['frames']-1)}))"
        eased=f"({progress})*({progress})*(3-2*({progress}))"
        zm=f"1+0.11*({eased})" if motion=='push' else f"1.11-0.11*({eased})"
        chain = (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
                 f"crop={w}:{h}:x='(iw-ow)*{fx:.4f}':y='(ih-oh)*{fy:.4f}',"
                 f"zoompan=z='{zm}':d=1:"
                 f"x='(iw-iw/zoom)*{fx:.4f}':y='(ih-ih/zoom)*{fy:.4f}':s={w}x{h}:fps={fps}")
    elif motion in ('pan-left', 'pan-right'):
        ww, hh = int(w * 1.10) // 2 * 2, int(h * 1.10) // 2 * 2
        fraction = f"min(1,max(0,t/{seg['duration']:.4f}))"
        fraction=f"({fraction})*({fraction})*(3-2*({fraction}))"
        shift = fraction if motion == 'pan-left' else f"(1-{fraction})"
        chain = (f"scale={ww}:{hh}:force_original_aspect_ratio=increase,"
                 f"crop={w}:{h}:x='(iw-ow)*{shift}':y='(ih-oh)*{fy:.4f}'")
    else:
        chain = (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
                 f"crop={w}:{h}:x='(iw-ow)*{fx:.4f}':y='(ih-oh)*{fy:.4f}'")
    if seg.get('crop_px'):
        x,y,cw,ch=seg['crop_px'];chain=f"crop={cw}:{ch}:{x}:{y},"+chain
    color = {
        'neutral': 'null',
        'raw-power': 'eq=contrast=1.16:brightness=-0.028:saturation=0.86,vignette=angle=PI/5,unsharp=5:5:0.65',
        'premium': 'eq=contrast=1.06:brightness=0.010:saturation=0.95,vignette=angle=PI/4',
        'clean': 'eq=contrast=1.04:brightness=0.003:saturation=1.05'
    }[cfg['preset']]
    # Explicit impact flashes are a cut treatment, never a full-scene AI re-render.
    flash = ',fade=t=in:st=0:d=0.085:color=white' if seg['impact'] else ''
    return f"fps={fps},{chain},fps={fps},setsar=1,{color}{flash},format=yuv420p"


def ass_time(seconds):
    centis = int(round(seconds * 100))
    h, remainder = divmod(centis, 360000)
    m, remainder = divmod(remainder, 6000)
    s, cs = divmod(remainder, 100)
    return f'{h}:{m:02d}:{s:02d}.{cs:02d}'


def ass_escape(value):
    # Reject control codes, escape ASS control syntax and line breaks.
    return value.replace('\\', '').replace('{', '｛').replace('}', '｝').replace('\r', '').replace('\n', r'\N')


def write_ass(path, cues, cfg):
    w, h = cfg['width'], cfg['height']
    # Safe region derived from ad guidance, conservatively used for organic too.
    title_y, cap_y = int(h * .40), int(h * .59)
    multiplier = w / 1080
    fontsize = int(83 * multiplier)
    capsize = int(58 * multiplier)
    outline = max(2, int(4 * multiplier))
    content = f'''[Script Info]
Title: vidMOS timeline typography
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Impact,{cfg.get("font_name","DejaVu Sans")},{fontsize},&H00FFFFFF,&H00FFFFFF,&H00110E0D,&H80000000,1,0,0,0,100,100,-1,0,1,{outline},2,5,65,65,0,1
Style: Minimal,{cfg.get("font_name","DejaVu Sans")},{int(64*multiplier)},&H00FFFFFF,&H00FFFFFF,&H00151515,&H80000000,0,0,0,0,100,100,0,0,1,{outline},1,5,65,65,0,1
Style: Caption,{cfg.get("font_name","DejaVu Sans")},{capsize},&H00FFFFFF,&H00FFFFFF,&H000B1014,&H80000000,1,0,0,0,100,100,0,0,1,{outline},2,5,65,65,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    for cue in sorted(cues, key=lambda c: c['start']):
        sty = {'impact': 'Impact', 'minimal': 'Minimal', 'caption': 'Caption'}[cue['style']]
        # ASS \fad and \fsc* transitions: actual time-bound animation, not static stickers.
        animation = (r'{\an5\pos(%d,%d)\fscx113\fscy113\t(0,160,\fscx100\fscy100)\fad(65,120)}' % (w//2, title_y)
                     if sty == 'Impact' else
                     r'{\an5\pos(%d,%d)\fad(100,140)}' % (w//2, cap_y if sty == 'Caption' else title_y))
        px,py=cue.get('position_px',[w//2,cap_y if sty=='Caption' else title_y])
        oldpos=f'\\pos({w//2},{cap_y if sty=="Caption" else title_y})'
        animation=animation.replace(oldpos,f'\\pos({px},{py})')
        if 'font_size_px' in cue:animation=animation.replace('{','{'+f'\\fs{cue["font_size_px"]}',1)
        line = ass_escape(cue.get('display_text',cue['text']))
        # Manual line-breaks supported; auto wrap for long sentences via conservative hard limit.
        if 'display_text' not in cue and len(line) > 44 and r'\N' not in line:
            words, lines, current = line.split(), [], ''
            for word in words:
                if current and len(current) + len(word) + 1 > 24:
                    lines.append(current)
                    current = word
                else:
                    current = (current+' '+word).strip()
            if current: lines.append(current)
            if len(lines)>3:
                fail('Text cue exceeds the three-line readability limit; shorten text')
            line = r'\N'.join(lines)
        content += f"Dialogue: 0,{ass_time(cue['start'])},{ass_time(cue['end'])},{sty},,0,0,0,,{animation}{line}\n"
    path.write_text(content, encoding='utf-8')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for buf in iter(lambda: f.read(2**20), b''):
            h.update(buf)
    return h.hexdigest()


def inspect_export(path,cfg):
    actual=pinfo(path);v=actual['video'] or {};a=actual['audio'] or {}
    if (v.get('width'),v.get('height'),v.get('codec_name'))!=(cfg['width'],cfg['height'],'h264'):fail('Output dimensions/codec mismatch')
    if a.get('codec_name')!='aac':fail('Output audio codec mismatch')
    if Fraction(v.get('r_frame_rate','0/1'))!=Fraction(str(cfg['fps'])):fail('Output frame rate mismatch')
    frames=int(v.get('nb_frames') or 0);expected=sum(s['frames'] for s in cfg['segments'])
    if frames!=expected:fail(f'Output frame count {frames} != expected {expected}')
    video_duration=float(v.get('duration') or actual['format'].get('duration') or 0)
    audio_duration=float(a.get('duration') or 0)
    if abs(video_duration-cfg['total'])>1/float(Fraction(str(cfg['fps'])))+.002:fail('Video duration mismatch')
    if abs(audio_duration-video_duration)>.12:fail('Audio/video duration drift')
    run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-f','null','-'])
    r=subprocess.run(['ffmpeg','-nostdin','-v','info','-i',str(path),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,timeout=180)
    if r.returncode:raise RuntimeError('Audio measurement failed: '+r.stderr[-500:])
    chunks=re.findall(r'\{[^{}]*"input_i"[^{}]*\}',r.stderr,re.S)
    if not chunks:raise RuntimeError('Audio measurement result missing')
    d=json.loads(chunks[-1])
    def measured(key):
        x=float(d[key]);return x if math.isfinite(x) else None
    return {'technical_checks':{'full_decode':'PASS','frames':frames,'expected_frames':expected,'audio_video_duration_delta_s':round(audio_duration-video_duration,6)},
            'audio_measurement':{'method':'FFmpeg loudnorm input analysis of encoded output','integrated_lufs':measured('input_i'),'true_peak_dbtp':measured('input_tp'),'loudness_range_lu':measured('input_lra'),'silence_or_ungated':measured('input_i') is None,'listening_review':'NOT_RUN'},
            'creative_acceptance':'NOT_REVIEWED'}

def render(cfg,output,*,fast=False):
    requested=Path(output)
    if requested.is_symlink() or requested.with_suffix('.receipt.json').is_symlink():fail('Output symlinks are not supported')
    final=requested.resolve();receipt=final.with_suffix('.receipt.json')
    if final.suffix.lower()!='.mp4' or final.exists() or receipt.exists():fail('Choose a new MP4 output; previous results are immutable')
    final.parent.mkdir(parents=True,exist_ok=True)
    estimate=cfg['width']*cfg['height']*sum(s['frames'] for s in cfg['segments'])*1.6+cfg['total']*192000+100_000_000
    if shutil.disk_usage(final.parent).free<estimate:fail('Insufficient estimated temporary disk; lower resolution or use another backend')
    with tempfile.TemporaryDirectory(prefix='.vidmos-build-',dir=final.parent) as td:
        staged=Path(td)/'render.mp4';r=_render(cfg,staged,fast=fast)
        # The receipt can be sent to others: name the file, not the folders on this computer.
        r['output']=final.name
        staged_receipt=staged.with_suffix('.receipt.json');staged_receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        # Same-filesystem, exclusive hard links publish already checked bytes; no overwrite.
        os.link(staged,final)
        try:os.link(staged_receipt,receipt)
        except Exception:
            final.unlink();raise
    return {**r,'output':str(final)}

def _render(cfg, output, *, fast=False):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        fail('FFmpeg + ffprobe must be installed for local rendering')
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() != '.mp4':
        fail('Output must be an MP4')
    if output.exists() or output.with_suffix('.receipt.json').exists():
        fail('Output or receipt exists: choose a new filename; existing results are immutable')
    with tempfile.TemporaryDirectory(prefix='vidmos_',dir=output.parent) as temporary:
        tmp = Path(temporary)
        clip_paths = []
        for i, seg in enumerate(cfg['segments']):
            clip = tmp / f'seg_{i:03d}.mkv'
            params = ['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y']
            if seg['image']:
                params += ['-loop','1','-framerate',str(cfg['fps']),'-t',str(seg['duration']),'-i',str(seg['path'])]
            else:
                params += ['-ss',str(seg['in']),'-t',str(seg['duration']*seg['speed']),'-i',str(seg['path'])]
            inp = image_filter(seg,cfg)
            if seg['speed'] != 1 and not seg['image']:
                inp = f"setpts=(PTS-STARTPTS)/{seg['speed']:.5f},{inp}"
            keep_clip_audio = cfg['keep_source_audio'] and seg['has_audio']
            if keep_clip_audio:
                a_speed = seg['speed']
                atempo=[]
                while a_speed < 0.5:
                    atempo.append('atempo=0.5'); a_speed /= 0.5
                while a_speed > 2:
                    atempo.append('atempo=2.0'); a_speed /= 2
                atempo.append(f'atempo={a_speed:.5f}')
                audio_filter = ','.join(atempo) + f",aresample=48000,atrim=0:{seg['duration']:.5f},apad[a]"
                params += ['-filter_complex',f'[0:v]{inp}[v];[0:a]{audio_filter}',
                           '-map','[v]','-map','[a]']
            else:
                params += ['-f','lavfi','-t',str(seg['duration']),'-i','anullsrc=r=48000:cl=stereo',
                           '-vf',inp,'-map','0:v:0','-map','1:a:0']
            params += ['-r',str(cfg['fps']),'-t',str(seg['duration']),
                       '-c:v','ffv1','-level','3','-pix_fmt','yuv420p',
                       '-c:a','pcm_s16le','-ar','48000','-ac','2',str(clip)]
            run(params)
            clip_paths.append(clip)
        concat = tmp / 'concat.txt'
        concat.write_text(''.join(f"file '{f.name}'\n" for f in clip_paths), encoding='utf-8')
        merged = tmp / 'assembled.mkv'
        run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',
             '-f','concat','-safe','0','-i',str(concat),'-c','copy',str(merged)])
        final = ['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-i',str(merged)]
        audio_inputs = []
        if cfg['keep_source_audio']:
            audio_inputs.append(('source',0,cfg['source_gain']))
        if cfg['music']:
            if cfg['music_loop']:final += ['-stream_loop','-1']
            final += ['-ss',str(cfg['music_offset']),'-i',str(cfg['music'])]
            audio_inputs.append(('music',len([a for a in audio_inputs if a[1] != 0])+1,cfg['music_gain']))
        if cfg['voice']:
            final += ['-i',str(cfg['voice'])]
            audio_inputs.append(('voice',len([a for a in audio_inputs if a[1] != 0])+1,cfg['voice_gain']))
        vf = f"fps={cfg['fps']}"
        if cfg['cues']:
            ass = tmp / 'overlays.ass'
            write_ass(ass,cfg['cues'],cfg)
            vf += f",ass={ass.name}"  # relative to cwd=tmp: a path would need filter escaping
            if cfg.get('font_path'):
                fontdir=tmp/'fonts';fontdir.mkdir();shutil.copyfile(cfg['font_path'],fontdir/cfg['font_path'].name)
                vf += f":fontsdir={fontdir.name}"
        vf += ',format=yuv420p'
        final += ['-vf',vf]
        if audio_inputs:
            filters = []
            for kind, idx, gain in audio_inputs:
                delay=f",adelay={round(cfg['voice_delay']*1000)}:all=1" if kind=='voice' else ''
                filters.append(f'[{idx}:a]volume={gain:.4f},aresample=48000{delay},apad[a{idx}]')
            if cfg['duck_music']:
                mi=next(idx for kind,idx,g in audio_inputs if kind=='music');vi=next(idx for kind,idx,g in audio_inputs if kind=='voice')
                filters += [f'[a{vi}]asplit=2[voice_mix][voice_key]',f'[a{mi}][voice_key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=250:makeup=1[ducked]']
                filters.append('[voice_mix]anull[a_voice]');filters.append('[ducked]anull[a_music]')
            if len(audio_inputs) == 1:
                combined = f"[a{audio_inputs[0][1]}]"
            else:
                labels = ''.join('[a_voice]' if cfg['duck_music'] and kind=='voice' else '[a_music]' if cfg['duck_music'] and kind=='music' else f'[a{idx}]' for kind,idx,_ in audio_inputs)
                filters.append(f'{labels}amix=inputs={len(audio_inputs)}:duration=longest:normalize=0[amixed]')
                combined = '[amixed]'
            norm=f"loudnorm=I={cfg['target_lufs']}:LRA=11:TP=-1.5," if cfg['normalize_audio'] else ''
            filters.append(f'{combined}atrim=0:{cfg["total"]:.5f},asetpts=N/SR/TB,'
                           f'{norm}afade=t=out:st={max(0.,cfg["total"]-.25):.3f}:d=0.25[aout]')
            final += ['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[aout]']
        else:
            final += ['-map','0:v:0','-map','0:a:0']
        final += ['-c:v','libx264','-preset','ultrafast' if fast else 'medium',
                  '-crf','25' if fast else '18','-pix_fmt','yuv420p','-r',str(cfg['fps']),
                  '-c:a','aac','-b:a','192k','-ar','48000','-ac','2',
                  '-t',str(cfg['total']),'-movflags','+faststart',str(output)]
        run(final, cwd=tmp)
    actual = pinfo(output)
    vid = actual['video'] or {}
    aud = actual['audio'] or {}
    duration = float(actual['format'].get('duration', 0))
    if (vid.get('width'),vid.get('height'),vid.get('codec_name')) != (cfg['width'],cfg['height'],'h264'):
        fail('Output video format did not match declared H.264 profile')
    if aud.get('codec_name') != 'aac' or abs(duration-cfg['total']) > .3:
        fail('Audio codec or expected timeline duration failed QA')
    qa=inspect_export(output,cfg)
    receipt = {**qa,'status':'RENDERED_AND_TECHNICALLY_CHECKED', 'output':str(output), 'sha256':sha256(output),
               'dimensions':[vid.get('width'),vid.get('height')],'aspect_ratio':cfg['aspect_ratio'], 'fps':vid.get('r_frame_rate'),
               'duration_actual_s':duration, 'duration_intended_s':cfg['total'],
               'duration_requested_s':cfg.get('requested_total',cfg['total']),
               'timing_note':'Per-shot duration quantized to nearest output frame; original requests retained',
               'video_codec':'h264', 'audio_codec':'aac', 'preset':cfg['preset'],
               'segments':len(cfg['segments']), 'titles_and_captions':len(cfg['cues']),
               'rights_declaration':cfg['rights'],
               'color_checks':[{'status':s['color_status'],'source':s['source_color']} for s in cfg['segments']],
               'color_reference_display':'NOT_VERIFIED',
               'encoding_pipeline':{'intermediate':'FFV1/PCM','lossy_video_encodes':1,'lossy_audio_encodes':1,'tradeoff':'More temporary disk use; no universal speed claim'},
               'NOT_VERIFIED':['facial identity vs original','subject in-frame at all times',
                               'rights clearance','actual Instagram acceptance','creative performance'],
               'publish_authorized':False, 'input_assets':[{'segment':i,'filename':s['path'].name,'sha256':sha256(s['path'])} for i,s in enumerate(cfg['segments'])]}
    receipt_path = output.with_suffix('.receipt.json')
    receipt_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    return receipt


def beat_candidates(path):
    if not shutil.which('ffmpeg'): fail('ffmpeg required for beat candidates')
    audio = subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(path),'-t','90',
                            '-f','s16le','-ac','1','-ar','8000','pipe:1'], capture_output=True,check=True).stdout
    pcm = array.array('h');pcm.frombytes(audio)
    if not pcm: return []
    win=800  # 100 ms
    energies=[sum(abs(x) for x in pcm[i:i+win])/max(1,len(pcm[i:i+win])) for i in range(0,len(pcm),win)]
    diffs=[max(0.,energies[i]-energies[max(0,i-2)]) for i in range(len(energies))]
    median=sorted(diffs)[len(diffs)//2]
    threshold=max(200.,median*3)
    hits=[]
    for i in range(1,len(diffs)-1):
        if diffs[i] > threshold and diffs[i] >= diffs[i-1] and diffs[i] >= diffs[i+1]:
            t=round(i*.1,2)
            if not hits or t-hits[-1][0]>=.19: hits.append((t,round(diffs[i])))
    return [{'s':a,'relative_onset_strength':b} for a,b in hits[:150]]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest',help='JSON manifest; inputs relative to this file')
    ap.add_argument('--output',help='Output MP4; default beside manifest as reel.mp4')
    ap.add_argument('--validate-only',action='store_true')
    ap.add_argument('--fast-test',action='store_true',help='faster, lower-quality encode for smoke tests')
    ap.add_argument('--beat-candidates',action='store_true',help='inspect music only; no render')
    a=ap.parse_args()
    source=Path(a.manifest).resolve()
    try:
        if source.stat().st_size>2_000_000:fail('Manifest exceeds 2 MB')
        config=validate(strict_json(source.read_text(encoding='utf-8')), source.parent)
        if a.beat_candidates:
            print(json.dumps({'status':'HEURISTIC_ONLY','beats':beat_candidates(config['music']) if config['music'] else [],'warning':'Not a verified musical beat grid'},indent=2))
        elif a.validate_only:
            print(json.dumps({'status':'VALID','duration_s':config['total'],
                              'segments':len(config['segments']),'preset':config['preset']}))
        else:
            receipt=render(config,a.output or source.parent/'reel.mp4',fast=a.fast_test)
            print(json.dumps(receipt,ensure_ascii=False,indent=2))
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        print('vidMOS ERROR: '+str(exc),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__': sys.exit(main())
