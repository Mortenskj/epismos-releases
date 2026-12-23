"""Versioned pixel-based previews, measured asset handoffs and production checkpoints.

No generator, model API, server or scheduler. DRAFT is not approval. An export is
not a tested application runtime. Review receipts remain a human/host trust boundary.
"""
from __future__ import annotations
import argparse
import base64
import hashlib
import html
import importlib.util
import json
import math
from pathlib import Path
import tempfile
import zipfile
from PIL import Image, ImageDraw

# Load the actual sibling modules, not the unrelated Python stdlib queue module.
def sibling(name):
    spec=importlib.util.spec_from_file_location('petmos_'+name,Path(__file__).with_name(name+'.py'))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
q=sibling('queue');px=sibling('pixels')
TARGETS={'frames-v1','ember-assets-v1'}
MAX_TOTAL=256*1024*1024

def write_json(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')

def zip_new(output:Path,files:list[tuple[str,bytes]]) -> dict:
    output=Path(output)
    q.require(not output.exists() and not output.is_symlink(),'Use a new archive revision')
    q.require(output.suffix.lower()=='.zip','Expected ZIP output')
    q.require(len(files)<=3000 and sum(len(b) for _,b in files)<=MAX_TOTAL,'Archive exceeds local package budget')
    names=[n for n,_ in files]
    q.require(len(names)==len(set(n.casefold() for n in names)),'Duplicate/case-colliding archive paths')
    for n in names:
        q.require(n and not Path(n).is_absolute() and '..' not in Path(n).parts and '\\' not in n and ':' not in n,'Unsafe archive member')
    output.parent.mkdir(parents=True,exist_ok=True)
    # A new file is required; never append to an existing archive.
    with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED) as z:
        for name,body in files:z.writestr(name,body)
    with zipfile.ZipFile(output) as z:
        q.require(z.testzip() is None and z.namelist()==names,'Final ZIP re-open check failed')
        for name,body in files:q.require(q.digest(z.read(name))==q.digest(body),'Final ZIP byte mismatch')
    return {'path':str(output),'sha256':q.digest(output.read_bytes()),'bytes':output.stat().st_size,'files':len(files),'crc':'PASS'}

def characterize(root:Path,character:dict,target:str) -> tuple[dict,dict,list[tuple[str,bytes]]]:
    q.require(target in TARGETS,'This helper exports local asset handoffs only, not pets-v2 or an unverified runtime schema')
    q.require(isinstance(character,dict),'Character must be an object')
    q.require(character.get('schema_version')==1 and q.ID.fullmatch(character.get('character_id','')),'Invalid character identity/schema')
    states=character.get('states');q.require(isinstance(states,list) and 1<=len(states)<=64,'One to 64 explicit states required')
    forms=character.get('forms',[]);q.require(isinstance(forms,list),'Invalid forms')
    q.require(all(isinstance(f,dict) for f in forms),'Each form must be an object')
    form_ids=[f.get('id') for f in forms]
    q.require(all(isinstance(i,str) and q.ID.fullmatch(i) for i in form_ids) and len(form_ids)==len(set(form_ids)),'Invalid/duplicate forms')
    ids=[];compiled=[];reports=[];files=[];frame_count=0
    for state in states:
        q.require(isinstance(state,dict),'Each state must be an object')
        sid=state.get('id');q.require(isinstance(sid,str) and q.ID.fullmatch(sid) and sid not in ids,'Invalid/duplicate state ID');ids.append(sid)
        q.require(state.get('form') is None or state['form'] in form_ids,'State names an unknown form')
        paths=state.get('frames');q.require(isinstance(paths,list) and 1<=len(paths)<=512,'Real frame files required')
        frame_count+=len(paths);q.require(frame_count<=512,'Frame budget exceeded')
        source=[q.safe_path(root,p) for p in paths]
        geometry=state.get('geometry',character.get('geometry'));timing=state.get('timing_ms');air=state.get('airborne_indices',[])
        measured=px.inspect_sequence(source,geometry,timing,air);reports.append({'state_id':sid,**measured})
        outputs=[]
        for i,p in enumerate(source):
            body=p.read_bytes();q.require(body.startswith(b'\x89PNG\r\n\x1a\n'),'Export requires lossless PNG source bytes')
            rel=f'frames/{sid}/frame_{i+1:03d}.png';files.append((rel,body))
            outputs.append({'path':rel,'sha256':q.digest(body),'bytes':len(body),'source':q.file_ref(root,paths[i])})
        q.require(type(state.get('loop',True)) is bool,'Loop must be boolean')
        compiled.append({'id':sid,'form':state.get('form'),'geometry':geometry,'frames':outputs,'timing_ms':timing,'airborne_indices':air,'loop':state.get('loop',True)})
    q.require(sum(len(b) for _,b in files)<=MAX_TOTAL//2,'Frame bytes exceed preview budget')
    manifest={'schema':'petmos.asset-handoff/1','character_id':character['character_id'],'display_name':str(character.get('display_name',character['character_id'])),
              'target':target,'forms':forms,'states':compiled,'status':'DRAFT','runtime_acceptance':'NOT_RUN',
              'behavior_notes':character.get('behavior_notes',[]),'behavior_notes_status':'INTENT_ONLY; no behavior engine compiled'}
    report={'ok':all(r['ok'] for r in reports),'scope':'EXPORTED_FRAME_GEOMETRY_ONLY','states':reports,'visual_identity':'NOT_RUN','motion_review':'NOT_RUN','runtime_acceptance':'NOT_RUN'}
    return manifest,report,files

def preview_html(manifest:dict,frame_bytes:dict) -> str:
    data=[]
    for state in manifest['states']:
        data.append({'id':state['id'],'loop':state['loop'],'timing':state['timing_ms'],
                     'images':['data:image/png;base64,'+base64.b64encode(frame_bytes[f['path']]).decode() for f in state['frames']]})
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    title=html.escape(manifest['display_name'])
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>'''+title+''' — petMOS motion review</title><style>
*{box-sizing:border-box}body{font:16px system-ui;margin:clamp(10px,3vw,24px);max-width:1100px;overflow-wrap:anywhere}button{font:inherit;margin:4px;padding:8px;cursor:pointer}
#stage{width:min(100%,520px);height:min(70vh,520px);min-width:0;min-height:0;overflow:hidden;display:flex;align-items:center;justify-content:center;background:#eee;border:1px solid #aaa}
#sprite{display:block;width:100%;height:100%;min-width:0;min-height:0;object-fit:contain;object-position:center}
#contact{display:flex;gap:8px;flex-wrap:wrap;min-width:0}.tile{max-width:120px;border:1px solid #bbb;padding:6px}.tile img{display:block;width:110px;max-width:100%;height:135px;object-fit:contain}small{display:block}body.dark #stage,body.dark .tile{background:#222}body.dark .tile{color:#fff}
@media(prefers-reduced-motion:reduce){#notice:after{content:" Motion starts paused because reduced motion is enabled."}}
</style><h1>'''+title+'''</h1><p id="notice"><strong>DRAFT REVIEW</strong> — play motion and inspect every state. This preview is not approval or a tested application runtime.</p>
<div id="states" aria-label="Animation states"></div><p><button id="play">Play / pause</button><button id="next">Next frame</button><button id="backdrop">Light / dark background</button></p>
<div id="stage"><img id="sprite" alt="Character animation frame"></div><p id="position" aria-live="polite"></p><h2>Contact frames</h2><div id="contact"></div>
<script>
const states='''+payload+''';let selected=0,index=0,timer=null,finished=false,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches;
const sprite=document.getElementById('sprite'),position=document.getElementById('position'),contact=document.getElementById('contact');
function draw(){clearTimeout(timer);const s=states[selected];sprite.src=s.images[index];position.textContent=s.id+' — frame '+(index+1)+' / '+s.images.length+' — '+s.timing[index]+' ms';if(playing)timer=setTimeout(()=>{if(index+1===s.images.length&&!s.loop){playing=false;finished=true;draw();return;}index=(index+1)%s.images.length;draw();},s.timing[index]);}
function choose(i){selected=i;index=0;finished=false;contact.replaceChildren();states[i].images.forEach((src,n)=>{let tile=document.createElement('div');tile.className='tile';let img=document.createElement('img');img.src=src;img.alt=states[i].id+' frame '+(n+1);let label=document.createElement('small');label.textContent=(n+1)+' — '+states[i].timing[n]+' ms';tile.append(img,label);contact.append(tile)});draw();}
states.forEach((s,i)=>{let b=document.createElement('button');b.textContent=s.id;b.onclick=()=>choose(i);document.getElementById('states').append(b)});
document.getElementById('play').onclick=()=>{
  if(finished){index=0;finished=false}
  playing=!playing;draw();
};document.getElementById('next').onclick=()=>{playing=false;finished=false;index=(index+1)%states[selected].images.length;draw()};document.getElementById('backdrop').onclick=()=>document.body.classList.toggle('dark');choose(0);
</script></html>'''

def contact_sheet(output:Path,manifest:dict,frame_bytes:dict) -> None:
    import io
    flat=[(s['id'],i,f['path']) for s in manifest['states'] for i,f in enumerate(s['frames'])]
    width,height,cols=132,178,min(8,len(flat));sheet=Image.new('RGB',(cols*width,math.ceil(len(flat)/cols)*height),'white');draw=ImageDraw.Draw(sheet)
    for n,(sid,i,path) in enumerate(flat):
        im=Image.open(io.BytesIO(frame_bytes[path])).convert('RGBA');im.thumbnail((120,144))
        x,y=(n%cols)*width,(n//cols)*height;sheet.paste(im,(x+(width-im.width)//2,y+4),im)
        draw.text((x+4,y+150),f'{sid[:17]} / {i+1}',fill='black')
    sheet.save(output,format='PNG')

ANIMATION_PIXELS=64_000_000  # every frame of one state is decoded at once: 4 bytes a pixel, 256 MB

def animation_file(output:Path,frames:list[bytes],timing:list[int],loop:bool) -> bool:
    """One animated PNG with full transparency; browsers and most picture viewers play it.

    False, and no file, when the frames together are too large to hold decoded."""
    import io
    opened=[Image.open(io.BytesIO(body)) for body in frames]  # reads the size only
    if sum(image.width*image.height for image in opened)>ANIMATION_PIXELS:return False
    images=[image.convert('RGBA') for image in opened]
    images[0].save(output,format='PNG',save_all=True,append_images=images[1:],duration=timing,loop=0 if loop else 1,disposal=1,blend=0)
    return True

def make_preview(root:Path,character_path:str,target:str,output:Path) -> dict:
    root=Path(root).resolve();output=Path(output)
    q.require(not output.exists() and not output.is_symlink(),'Use a new preview revision')
    character=q.read_json(q.safe_path(root,character_path))
    manifest,report,files=characterize(root,character,target)
    output.mkdir(parents=True)
    for name,body in files:
        p=output/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
    write_json(output/'petmos.animation.json',manifest);write_json(output/'technical-qa.json',report)
    (output/'preview.html').write_text(preview_html(manifest,dict(files)),encoding='utf8')
    contact_sheet(output/'contact-sheet.png',manifest,dict(files))
    skipped=[]
    for state in manifest['states']:
        if len(state['frames'])>1 and not animation_file(output/f"animation-{state['id']}.png",[dict(files)[f['path']] for f in state['frames']],state['timing_ms'],state['loop']):skipped.append(state['id'])
    index={'schema':'petmos.package-index/1','status':'DRAFT','files':[q.file_ref(output,p.relative_to(output).as_posix()) for p in sorted(output.rglob('*')) if p.is_file()]}
    write_json(output/'package-index.json',index)
    return {'status':'DRAFT','geometry_ok':report['ok'],'animated_png_skipped_too_large':skipped,'index_sha256':q.digest((output/'package-index.json').read_bytes()),'path':str(output),'visual_review':'NOT_RUN','runtime_acceptance':'NOT_RUN'}

def require_motion_ack(temporal,approval):
    """An unusual loop seam cannot be silently approved by generic PASS."""
    q.require(isinstance(temporal,dict),'Motion diagnostics missing')
    q.require(temporal.get('ok') is True,'Failed temporal QA: repair motion or explicitly declare intentional holds before release')
    if temporal.get('loop_seam_review_required') is True:
        q.require(approval.get('loop_seam_reviewed') is True and
                  isinstance(approval.get('loop_seam_evidence'),str) and approval['loop_seam_evidence'].strip(),
                  'Large loop seam requires explicit playback review and evidence before release')


def validate_draft(draft: Path, archive: Path | None = None) -> dict:
    """Verify actual membership as well as hashes; CRC alone is not identity."""
    draft=Path(draft).resolve()
    index=q.read_json(q.safe_path(draft,'package-index.json'))
    q.require(isinstance(index,dict) and index.get('schema')=='petmos.package-index/1','Unknown index')
    refs=index.get('files')
    q.require(isinstance(refs,list) and 1<=len(refs)<=2999,'Invalid/empty draft inventory')
    q.require(all(isinstance(r,dict) and set(r)=={'path','sha256','bytes'} and
                  isinstance(r.get('path'),str) for r in refs),'Invalid index references')
    names=[r['path'] for r in refs]
    q.require(len(names)==len(set(n.casefold() for n in names)) and 'package-index.json' not in names,
              'Duplicate or self-referencing draft inventory')
    actual={p.relative_to(draft).as_posix() for p in draft.rglob('*') if p.is_file()}
    q.require(actual==set(names)|{'package-index.json'},'DRAFT_INVENTORY_MISMATCH: omitted or unindexed files')
    required={'preview.html','contact-sheet.png','petmos.animation.json','technical-qa.json'}
    q.require(required<=set(names),'Draft is missing required delivery artifacts')
    for r in refs:
        q.require(q.file_ref(draft,r['path'])==r,'DRAFT_DRIFT: Preview/frame/QA bytes changed since review')
    manifest=q.read_json(q.safe_path(draft,'petmos.animation.json'))
    states=manifest.get('states')
    q.require(isinstance(states,list) and states,'No animation states')
    frame_names=[]
    for state in states:
        q.require(isinstance(state,dict) and isinstance(state.get('frames'),list) and state['frames'],
                  'No actual animation frames')
        for frame in state['frames']:
            q.require(isinstance(frame,dict) and frame.get('path') in names,'Unindexed manifest frame')
            q.require(q.file_ref(draft,frame['path'])['sha256']==frame.get('sha256'),'Manifest/frame drift')
            frame_names.append(frame['path'])
    q.require(len(frame_names)==len(set(frame_names)),'Duplicate manifest frame path')
    q.require({n for n in names if n.startswith('frames/')}==set(frame_names),'Frame inventory contradicts manifest')
    if archive is not None:
        archive=Path(archive)
        q.require(archive.is_file() and not archive.is_symlink(),'Missing regular draft archive')
        try:
            with zipfile.ZipFile(archive) as z:
                infos=z.infolist();members=[i.filename for i in infos]
                q.require(len(infos)<=3000 and sum(i.file_size for i in infos)<=MAX_TOTAL,'Archive exceeds local budget')
                q.require(len(members)==len(set(members)) and set(members)==actual,
                          'DRAFT_ARCHIVE_MISMATCH: archive membership differs from reviewed draft')
                for info in infos:
                    q.require(not info.is_dir() and not(info.flag_bits&1) and (info.external_attr>>16)&0o170000!=0o120000,
                              'Unsupported encrypted/directory/symlink archive member')
                    q.require(q.digest(z.read(info))==q.file_ref(draft,info.filename)['sha256'],
                              'DRAFT_ARCHIVE_MISMATCH: different content bytes')
        except (zipfile.BadZipFile,RuntimeError,NotImplementedError) as exc:
            raise ValueError('DRAFT_ARCHIVE_CORRUPT: '+str(exc)) from exc
    return index


def release(draft:Path,approval_path:Path,output:Path) -> dict:
    draft=Path(draft).resolve();index=validate_draft(draft);approval=q.read_json(Path(approval_path))
    q.require(index.get('schema')=='petmos.package-index/1','Unknown index')
    q.require(approval.get('index_sha256')==q.digest((draft/'package-index.json').read_bytes()),'Review does not bind to this exact preview revision')
    if (draft/'temporal-qa.json').exists():require_motion_ack(q.read_json(q.safe_path(draft,'temporal-qa.json')),approval)
    if (draft/'layered-provenance.json').exists():
        layered=q.read_json(q.safe_path(draft,'layered-provenance.json'))
        q.require(layered.get('schema')=='petmos.layered-source-provenance/1','Unknown layer provenance')
        q.require(all(approval.get(k)=='PASS' for k in ('layer_alignment','facial_expression','layer_identity')),
                  'Layered animation requires reviewed alignment, independent expression and source identity')
        q.require(isinstance(approval.get('layer_evidence'),str) and approval['layer_evidence'].strip(),
                  'Actual face/FX layer playback review evidence required')
    q.require(all(approval.get(k)=='PASS' for k in ['identity','motion','edges']), 'Identity, motion and edge review are required')
    q.require(approval.get('approved') is True and all(isinstance(approval.get(k),str) and approval[k].strip() for k in ['reviewer','evidence','decision_evidence']),'Actual visual and approval provenance required')
    files=[]
    for r in index['files']:
        q.require(q.file_ref(draft,r['path'])==r,'Preview/frame/QA bytes changed since review')
        files.append((r['path'],q.safe_path(draft,r['path']).read_bytes()))
    manifest=q.read_json(q.safe_path(draft,'petmos.animation.json'));q.require(manifest['target'] in TARGETS,'Wrong target')
    technical=[]
    for s in manifest['states']:
        geometry=s['geometry']
        if manifest['target']=='ember-assets-v1':q.require(geometry.get('reference_height_px') is not None,'Measure the actual Ember reference height before release')
        paths=[q.safe_path(draft,f['path']) for f in s['frames']]
        q.require(all(q.file_ref(draft,f['path'])['sha256']==f['sha256'] for f in s['frames']),'Manifest/frame drift')
        report=px.inspect_sequence(paths,geometry,s['timing_ms'],s['airborne_indices']);q.require(report['ok'],'Exact release frames failed geometry QA');technical.append(report)
    q.require(technical and q.read_json(q.safe_path(draft,'technical-qa.json')).get('ok') is True,'Missing/failed technical QA')
    receipt={'schema':'petmos.release-receipt/1','status':'APPROVED_LOCAL_ASSET_HANDOFF','index_sha256':approval['index_sha256'],'technical_geometry':'PASS','visual_review':approval,'runtime_acceptance':'NOT_RUN','preview_status':'The preserved preview says DRAFT; this separate receipt records approval of those exact bytes.'}
    files.extend([('package-index.json',(draft/'package-index.json').read_bytes()),('release-receipt.json',q.canonical(receipt)),('approval.json',q.canonical(approval))])
    return {**zip_new(Path(output),files),'status':'APPROVED_LOCAL_ASSET_HANDOFF','runtime_acceptance':'NOT_RUN'}

def layered_builds(root:Path) -> list:
    path=q.safe_path(root,'layered-builds.json',must_exist=False)
    if not path.exists():return []
    data=q.read_json(path)
    q.require(isinstance(data,dict) and data.get('schema')=='petmos.layered-builds/1','Invalid layered build registry')
    builds=data.get('builds')
    q.require(isinstance(builds,list) and len(builds)<=128,'Invalid layered build count')
    q.require(all(isinstance(b,dict) and set(b)=={'spec','output','index_sha256'} and
                  all(isinstance(v,str) and v for v in b.values()) for b in builds),'Invalid layered build reference')
    q.require(len({b['output'] for b in builds})==len(builds),'Duplicate layered build reference')
    return builds

def check_layered_build_slot(root:Path,output_relative:str) -> list:
    builds=layered_builds(root)
    q.require(len(builds)<128,'Layered build registry is full; checkpoint this run')
    q.require(all(b['output']!=output_relative for b in builds),'Layered output already registered')
    return builds

def record_layered_build(root:Path,spec_path:str,output_relative:str) -> None:
    builds=check_layered_build_slot(root,output_relative)
    out=q.safe_path(root,output_relative,must_exist=False)
    builds.append({'spec':q.file_ref(root,spec_path)['path'],'output':output_relative,
                   'index_sha256':q.file_ref(out/'draft','package-index.json')['sha256']})
    q.atomic_json(root/'layered-builds.json',{'schema':'petmos.layered-builds/1','builds':builds})

def layered_checkpoint_refs(root:Path,build:dict) -> set:
    layer=sibling('layered');spec_path=build['spec'];out=q.safe_path(root,build['output'],must_exist=False)
    spec,refs=layer.parse(root,spec_path)
    result=layer.next_action(root,spec_path,build['output'])
    q.require(result['status']=='DELIVER_EXISTING_LAYERED_DRAFT','Layered checkpoint requires a complete existing build')
    draft=out/'draft';index=validate_draft(draft,out/'DRAFT-layered-animation.zip')
    if build.get('index_sha256'):
        q.require(q.file_ref(draft,'package-index.json')['sha256']==build['index_sha256'],'Registered layered build drift')
    wanted={spec_path,*refs}
    for name in ('character.json','layered-qa.json','DRAFT-layered-animation.zip','draft/package-index.json'):
        wanted.add((out/name).relative_to(root).as_posix())
    wanted.update((draft/r['path']).relative_to(root).as_posix() for r in index['files'])
    character=q.read_json(q.safe_path(out,'character.json'))
    for state in character['states']:
        for path in state['frames']:
            q.require(q.safe_path(root,path).is_relative_to(out),'Layered frame outside its build')
            wanted.add(path)
    return wanted

def checkpoint(root:Path,output:Path,*,layered_spec:str|None=None,layered_output:str|None=None) -> dict:
    root=Path(root).resolve();wanted=set()
    q.require(bool(layered_spec)==bool(layered_output),'Provide both layered spec and output')
    builds=layered_builds(root)
    if builds:wanted.add('layered-builds.json')
    # A layered run made only from supplied artwork has no generation queue.
    queued=(root/'queue.json').exists() or not (builds or layered_spec)
    run=q.Run.load(root) if queued else None
    if run:wanted.add('queue.json')
    if layered_spec:
        matches=[b for b in builds if b['output']==layered_output]
        q.require(not matches or matches[0]['spec']==layered_spec,'Layered spec conflicts with registered output')
        if not matches:builds.append({'spec':layered_spec,'output':layered_output})
    for build in builds:wanted.update(layered_checkpoint_refs(root,build))
    for a in run.data['plan']['assets'] if run else []:wanted.add(a['path'])
    for d in run.data['dispatches'] if run else []:
        for j in d['jobs']:
            wanted.update(r['path'] for r in j.get('result',{}).get('outputs',[]))
            wanted.update(r['path'] for r in j.get('acceptance',{}).values())
    if (root/'character.json').exists():
        wanted.add('character.json');c=q.read_json(q.safe_path(root,'character.json'))
        wanted.update(c.get('checkpoint_extra_paths',[]))
        for s in c.get('states',[]):wanted.update(s.get('frames',[]))
        for a in c.get('assets',[]):
            if a.get('path'):wanted.add(a['path'])
    if run:wanted.update(sibling('production').checkpoint_refs(run))
    q.require(len(wanted)<=2999,'Checkpoint file count exceeded')
    files=[(q.file_ref(root,p)['path'],q.safe_path(root,p).read_bytes()) for p in sorted(wanted)]
    files.append(('CHECKPOINT_NOTICE.md',b'# petMOS production checkpoint\n\nContains source and draft work, not an approved release. Resume queue.json, or the layered build when there is no queue, in an actual later user turn. No process is running in the background. No credentials, external storage or permanent chat filesystem is provided.\n'))
    return {**zip_new(Path(output),files),'status':'PRODUCTION_CHECKPOINT','next':run.plan_next() if run else {'action':'DELIVER_EXISTING_LAYERED_DRAFT'}}

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='op',required=True)
    v=s.add_parser('preview');v.add_argument('run',type=Path);v.add_argument('--character',default='character.json');v.add_argument('--target',choices=sorted(TARGETS),default='frames-v1');v.add_argument('--output',type=Path,required=True)
    r=s.add_parser('release');r.add_argument('draft',type=Path);r.add_argument('--approval',type=Path,required=True);r.add_argument('--output',type=Path,required=True)
    c=s.add_parser('checkpoint');c.add_argument('run',type=Path);c.add_argument('--output',type=Path,required=True);c.add_argument('--layered-spec');c.add_argument('--layered-output')
    a=p.parse_args()
    try:
        if a.op=='preview':result=make_preview(a.run,a.character,a.target,a.output)
        elif a.op=='release':result=release(a.draft,a.approval,a.output)
        else:result=checkpoint(a.run,a.output,layered_spec=a.layered_spec,layered_output=a.layered_output)
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(json.dumps({'status':'BLOCKED','reason':str(exc)}));return 2
if __name__=='__main__':raise SystemExit(main())
