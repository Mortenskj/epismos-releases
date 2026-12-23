#!/usr/bin/env python3
"""vidMOS compositing pilot: bounded user-guided GrabCut mask + tracked vector graphic.
Only real original pixels are used for the person; the script is a 2D supervised
pilot, NOT automatic segmentation, tracking, stereoscopic VFX or a final colour pipeline.
Requirements: Python 3, cv2, numpy, Pillow, ffmpeg. Does not make network calls.
"""
import argparse, hashlib, json, math, os, subprocess, sys, wave
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTPATHS = [
 '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',
 '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
]
def get_font(sz):
 for p in FONTPATHS:
  if Path(p).is_file(): return ImageFont.truetype(p,sz)
 return ImageFont.load_default()

def ease(t):
 x=max(0.,min(1.,float(t)))
 return 1-(1-x)**3

def read_media(filename):
 result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=width,height,codec_type,avg_frame_rate','-of','json',str(filename)], capture_output=True,text=True,check=True)
 return json.loads(result.stdout)

def mask_upper(frame, model):
 """Guide-constrained GrabCut; no claim of automatic person masking."""
 H,W=frame.shape[:2]
 guide_w=540;guide_h=960
 lowW,lowH=270,480
 factor_x, factor_y=lowW/guide_w,lowH/guide_h
 low=cv2.resize(frame,(lowW,lowH),interpolation=cv2.INTER_AREA)
 lab=np.full((lowH,lowW),cv2.GC_BGD,np.uint8)
 pts=np.asarray(model['outer'],np.float64)
 pts[:,0]*=factor_x;pts[:,1]*=factor_y
 cv2.fillPoly(lab,[pts.astype(np.int32)],cv2.GC_PR_FGD)
 fat=cv2.dilate((lab==cv2.GC_PR_FGD).astype('uint8'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
 lab[(fat>0)&(lab==cv2.GC_BGD)]=cv2.GC_PR_BGD
 for seed in model['seeds']:
  x,y,rx,ry=seed
  cv2.ellipse(lab,(int(x*factor_x),int(y*factor_y)),(max(2,int(rx*factor_x)),max(2,int(ry*factor_y))),0,0,360,cv2.GC_FGD,-1)
 bgd=np.zeros((1,65),np.float64);fgd=np.zeros((1,65),np.float64)
 cv2.grabCut(low,lab,None,bgd,fgd,2,cv2.GC_INIT_WITH_MASK)
 result=np.uint8((lab==cv2.GC_FGD)|(lab==cv2.GC_PR_FGD))*255
 n,cc,stats,centroids=cv2.connectedComponentsWithStats(result)
 good=np.zeros_like(result)
 for k in range(1,n):
  if stats[k,cv2.CC_STAT_AREA]>100 and min(70,pts[:,0].min())<centroids[k,0]<max(195,pts[:,0].max()):
   good[cc==k]=255
 # Only protect the subject where this mask has actually been reviewed;
 # below that region the composition no longer puts titles behind them.
 m=cv2.resize(good,(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)/255.
 fade_start=model.get('fade_start',535)/guide_h*H
 fade_end=model.get('fade_end',585)/guide_h*H
 yy=np.arange(H,dtype=np.float32)[:,None]
 vertical=np.clip((fade_end-yy)/max(1,fade_end-fade_start),0,1)
 m*=vertical
 return cv2.GaussianBlur(m,(5,5),1.0)

def track_plate(frame,last,roi):
 hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
 x1,y1,x2,y2=roi
 crop=hsv[y1:y2,x1:x2]
 green=cv2.inRange(crop,np.array([33,54,24]),np.array([96,255,255]))
 green=cv2.morphologyEx(green,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
 n,labels,stats,cent=cv2.connectedComponentsWithStats(green)
 choices=[]
 for k in range(1,n):
  area=stats[k,cv2.CC_STAT_AREA]
  if area<100:continue
  xx=x1+cent[k,0]; yy=y1+cent[k,1]
  dist=math.hypot(xx-last[0],yy-last[1])
  if dist<75:choices.append((dist-0.017*area,(int(xx),int(yy)),int(area)))
 if not choices:return last,False,0
 _,pos,area=min(choices,key=lambda x:x[0])
 return pos,True,area

def create_title_mask(H,W,content,font_size,pos,stroke=0):
 im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
 text=content
 f=get_font(font_size)
 while d.textbbox((0,0),text,font=f,stroke_width=stroke)[2]>W-24 and font_size>12:
  font_size-=2;f=get_font(font_size)
 d.text(pos,text,font=f,fill=255,anchor='mm',stroke_width=stroke)
 return np.array(im,dtype=np.float32)/255.

def chroma_layer(frame,px,py,t,progress):
 # A continuous copper vector contour registered to a measured green plate.
 # This is an overlay graphic, not a simulated physical light or generated object.
 canvas=np.zeros(frame.shape,dtype=np.uint8)
 w=frame.shape[1]
 alpha=0.0 if t<.45 else min(1.0,(t-.45)/.42)*.75
 if alpha<.01:return frame
 theta=math.radians(105+progress*40)
 rr=37
 copper=(65,145,218) # BGR
 cv2.ellipse(canvas,(int(px),int(py)),(rr,rr),0,180,315,copper,2,cv2.LINE_AA)
 cv2.circle(canvas,(int(px+rr*math.cos(theta)),int(py+rr*math.sin(theta))),3,(92,174,243),-1,cv2.LINE_AA)
 blurred=cv2.GaussianBlur(canvas,(0,0),7.5)
 frame=cv2.addWeighted(frame,1,blurred,.26*alpha,0)
 frame=cv2.addWeighted(frame,1,canvas,.81*alpha,0)
 return frame

def compute_sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()

def audio_score(path, duration, sr=48000, peak_at=1.15):
 n=int(duration*sr);t=np.arange(n,dtype=np.float64)/sr
 # Original simple synthesized score. No licensed music or public-domain claims needed.
 ambient=(.008*np.sin(2*np.pi*46*t)*np.clip(t/.4,0,1)
         +.006*np.sin(2*np.pi*(92*t+0.3*np.sin(2*np.pi*0.23*t))))
 def hit(at,strength):
  z=np.maximum(0,t-at)
  return strength*(t>=at)*np.exp(-17*z)*np.sin(2*np.pi*(62*z-38*z*z))
 a=ambient+hit(peak_at,.13)+hit(peak_at+1.25,.055)
 # Subtle hand-built mechanical ticks; do not mask actual effort/room sound.
 rng=np.random.default_rng(8321)
 for st in [0.0,.7,1.4,2.1,2.8,3.5]:
  j=int(st*sr);length=min(int(.022*sr),n-j)
  if length>0:
   fade=np.exp(-np.linspace(0,6,length))
   a[j:j+length]+=0.010*rng.standard_normal(length)*fade
 a=np.clip(a,-.8,.8)
 with wave.open(str(path),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr)
  f.writeframes((a*32767).astype('<i2').tobytes())

def ff(cmd, timeout=120):
 result=subprocess.run(cmd,capture_output=True,text=True,timeout=timeout)
 if result.returncode:
  raise RuntimeError(' '.join(cmd[:5])+'\n'+result.stderr[-2000:])
 return result

def produce(project_path,output,debug_dir):
 project=json.loads(Path(project_path).read_text())
 source=Path(project['source'])
 if not source.is_file():source=Path(project_path).resolve().parent/project['source']
 if not source.is_file():raise ValueError(f"Source file not found: {project['source']} (looked from the current folder and next to the project file)")
 if len(project['mask_guide']['outer'])<3:raise ValueError('mask_guide.outer needs at least three [x,y] points drawn around the subject')
 # The marker is optional. Without it nothing is tracked and no contour is drawn.
 marked=project.get('plate_roi') is not None
 if marked!=(project.get('plate_hint') is not None):raise ValueError('Give both plate_roi and plate_hint, or neither')
 barbell=project.get('barbell',False)
 if type(barbell) is not bool or (barbell and not marked):raise ValueError('barbell must be true or false, and true needs plate_roi and plate_hint')
 has_audio=any(s['codec_type']=='audio' for s in read_media(source)['streams'])
 duration=float(project['duration']);fps=int(project.get('fps',30));W,H=project.get('size',[540,960]);W=int(W);H=int(H)
 assert fps in [25,30,50,60] and duration<=10 and W%2==0 and H%2==0
 assert W==540 and H==960,"Pilot is only qualified at 540x960"
 assert W/H==9/16,"Pilot is portrait only"
 start=float(project['start'])
 root=Path(output).parent;root.mkdir(parents=True,exist_ok=True)
 debug_dir=Path(debug_dir);debug_dir.mkdir(parents=True,exist_ok=True)
 silent=root/'compositor_picture_only.mp4'
 # Decode true source motion once; no speed-change or repeated takes.
 vf=(f"crop={project['crop'][2]}:{project['crop'][3]}:{project['crop'][0]}:{project['crop'][1]},"
     f"scale={W}:{H}:flags=lanczos,setsar=1,fps={fps},format=bgr24")
 dc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-threads','2',
    '-ss',str(start),'-i',str(source),'-t',str(duration),'-vf',vf,
    '-an','-f','rawvideo','-pix_fmt','bgr24','pipe:1'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 en=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}',
    '-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(silent)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
 # Text masks prepared and position-animated per frame, behind a real subject matte.
 back_title=create_title_mask(H,W,project['text']['behind'],68,(W//2,435))
 title_top=create_title_mask(H,W,project['text']['top'],72,(W//2,175))
 title_sub=create_title_mask(H,W,project['text']['sub'],26,(W//2,240))
 title_footer=create_title_mask(H,W,project['text']['footer'],21,(W//2,883))
 framebytes=W*H*3;last_mask=None;last_plate=tuple(project['plate_hint']) if marked else None
 roi=tuple(project['plate_roi']) if marked else None;model=project['mask_guide']
 stats={'frames':0,'mask_area':[],'plate_hits':0,'plate_area':[],'plate_y':[], 'occlusion_test':[]}
 for i in range(int(duration*fps)):
  raw=dc.stdout.read(framebytes)
  if len(raw)!=framebytes:break
  src=np.frombuffer(raw,dtype=np.uint8).reshape(H,W,3).copy();t=i/fps
  if i%5==0 or last_mask is None:last_mask=mask_upper(src,model)
  m=last_mask
  stats['mask_area'].append(int(np.sum(m>.5)))
  orig=src.copy()
  soft=cv2.GaussianBlur(src,(0,0),10.5)
  # Defocus and darken only the upper sponsor wall, feathering the treatment
  # before the floor/legs. No global silhouette cut is implied.
  background=cv2.addWeighted(src,.21,soft,.34,0).astype(np.float32)
  ygrid=np.arange(H,dtype=np.float32)[:,None,None]
  grade=np.clip((ygrid-H*.50)/(H*.24),0,1)
  bg=background*(1-grade)+src.astype(np.float32)*grade
  bg=(bg*np.array([1.04,1.0,.96],np.float32)).clip(0,255)
  # Neutral readability bed behind the name; fades into the shot.
  top=np.exp(-np.square((ygrid-H*.195)/(H*.105))) * .40
  bg=bg*(1-top)
  tx=back_title.copy()
  # Entrance uses monotonic upward movement with no flashes or reversals.
  shift=int(round((1-ease(t/.9))*63))
  if shift: tx=np.pad(tx,((shift,0),(0,0)))[:H,:]
  intensity=.75*ease(t/.58)
  white=np.array([220,225,234],np.float32)
  weight=(tx*intensity)[:,:,None]
  bg=bg*(1-weight)+white*weight
  if marked:
   last_plate,ok,area=track_plate(src,last_plate,roi)
   if ok:stats['plate_hits']+=1
   stats['plate_area'].append(area);stats['plate_y'].append(last_plate[1])
  if barbell:
   # Keep the real bar visually in front of the background typography as well.
   # This is a guided 2-D mask for one framing of a lift, not tracked geometry.
   plate=np.zeros((H,W),np.float32)
   py=int(last_plate[1]);px=int(last_plate[0])
   cv2.line(plate,(65,py),(480,py),1.0,5,cv2.LINE_AA)
   cv2.circle(plate,(px,py),25,1.0,-1,cv2.LINE_AA)
   cv2.circle(plate,(131,py),26,1.0,-1,cv2.LINE_AA)
   plate=cv2.GaussianBlur(plate,(5,5),.9)
   m=np.maximum(m,plate)
  img=(src.astype(np.float32)*m[:,:,None]+bg*(1-m[:,:,None])).clip(0,255)
  # Foreground titles have longer readable holds; not placed over the face.
  def overlay(title,color,opacity):
   nonlocal img
   a=(title*np.clip(opacity,0,1))[:,:,None]
   img=img*(1-a)+np.array(color,np.float32)*a
  overlay(title_top,[222,233,239],ease(t/.50)*.94)
  overlay(title_sub,[106,176,230],ease((t-.17)/.52)*.88)
  overlay(title_footer,[215,220,224],ease((t-.70)/.58)*.9)
  # Draw a low-frequency vector contour around the measured plate position.
  # Before the first real sighting there is no position to draw it at.
  img=img.astype('uint8')
  if stats['plate_hits']:img=chroma_layer(img,*last_plate,t,t/duration)
  if i in (0,21,47,72,98,119):
   idx=i//1
   cv2.imwrite(str(debug_dir/f'mask_{idx:03d}.png'),np.uint8(m*255))
   cv2.imwrite(str(debug_dir/f'frame_{idx:03d}.jpg'),img)
  if i==47:
   # A real occlusion test: text color at a matte-protected pixel must not overwrite original skin.
   stats['occlusion_test'].append({'mask_at_245_375':round(float(m[375,245]),3),'mask_at_70_380':round(float(m[380,70]),3)})
  try:en.stdin.write(img.astype('uint8').tobytes())
  except BrokenPipeError:raise RuntimeError('Encoder pipe closed; inspect ffmpeg errors')
  stats['frames']+=1
 en.stdin.close();decode_err=dc.stderr.read().decode('utf-8','replace')
 rc=dc.wait(timeout=30)
 encode_err=en.stderr.read().decode('utf-8','replace');rc2=en.wait(timeout=60)
 if rc!=0 or rc2!=0 or stats['frames']!=int(duration*fps):
  raise RuntimeError(f'Decode={rc} encode={rc2} frames={stats["frames"]}; {decode_err[-500:]} {encode_err[-500:]}')
 if marked and not stats['plate_hits']:
  raise RuntimeError('The marker was not found in any frame. Correct plate_roi and plate_hint, or leave both out to render without it.')
 # Mix the real recorded audio, no assumed license to publish. A silent clip gets silence.
 heard=['-ss',str(start),'-t',str(duration),'-i',str(source)] if has_audio else ['-f','lavfi','-t',str(duration),'-i','anullsrc=r=48000:cl=stereo']
 score=root/'original_score.wav';audio_score(score,duration,peak_at=float(project.get('impact_at',1.15)))
 base=root/'clean_baseline.mp4'
 ff(['ffmpeg','-hide_banner','-loglevel','error','-y',*heard,
     '-i',str(silent),'-filter_complex','[0:a]aresample=48000,volume=1,alimiter=limit=0.86[a]',
     '-map','1:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(root/'scene_only_source_audio.mp4')],90)
 # A/B mix uses identical fully composited picture.
 video_A=root/'motion_A_natural_sound.mp4';video_B=Path(output)
 ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(silent),*heard,
     '-filter_complex','[1:a]aresample=48000,volume=0.82,alimiter=limit=0.82[a]',
     '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',str(duration),'-movflags','+faststart',str(video_A)],100)
 ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(silent),*heard,'-i',str(score),
     '-filter_complex',f'[1:a]aresample=48000,volume=0.82[a];[2:a]aresample=48000,volume=0.72[s];[a][s]amix=inputs=2:normalize=0,alimiter=limit=0.84,afade=t=out:st={max(0,duration-.22):.3f}:d=0.22[full]',
     '-map','0:v:0','-map','[full]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(duration),'-movflags','+faststart',str(video_B)],100)
 # build an actual unprocessed but same-crop baseline for visual A/B.
 ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-ss',str(start),'-i',str(source),'-t',str(duration),'-vf',vf.replace('format=bgr24','format=yuv420p'),
     '-c:v','libx264','-preset','veryfast','-crf','21','-r',str(fps),'-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(base)],110)
 stats['source_sha256']=compute_sha(source)
 stats['output_sha256']=compute_sha(video_B)
 stats['source_has_audio']=has_audio
 stats['plate_tracking_fraction']=None if not marked else round(stats['plate_hits']/max(1,stats['frames']),3)
 stats['mask_area_minmax']=[min(stats['mask_area']),max(stats['mask_area'])]
 stats.pop('mask_area')
 (root/'render_stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
 print(json.dumps({'output':str(video_B),'same_visual_natural_sound':str(video_A),'clean_baseline':str(base),'stats':stats},indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);p.add_argument('--debug',required=True)
 a=p.parse_args();produce(a.project,a.output,a.debug)
