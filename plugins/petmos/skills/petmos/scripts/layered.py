"""petMOS 0.2.0-rc.5: deterministic, hash-locked layered animation from actual source art.

This is NOT a drawing or rig-recovery engine. Source body/face/FX pixels and
face masks must be supplied as genuine assets and registered on the same canvas.
Native image calls are not intercepted. This produces only DRAFT deliverables.
"""
from __future__ import annotations
import argparse
import importlib.util
import json
import shutil
import tempfile
from pathlib import Path
from PIL import Image, ImageChops


def sibling(name):
    spec = importlib.util.spec_from_file_location('petmos_'+name, Path(__file__).with_name(name+'.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

q=sibling('queue');px=sibling('pixels');bundle=sibling('bundle');imp=sibling('importer')
KINDS={'coal_base','body','eyes','mouth','fx','other'}
MAX_ESTIMATED_WORKING_BYTES=256*1024*1024


def string(x):
    return isinstance(x,str) and bool(x.strip())


def source(root, entry, *, mask=False, canvas=None):
    q.require(isinstance(entry,dict) and set(entry)=={'path','sha256'},'Each source must declare exact path and SHA-256')
    q.require(string(entry['path']) and isinstance(entry['sha256'],str) and len(entry['sha256'])==64,'Invalid source reference')
    real=q.file_ref(root,entry['path'])
    q.require(real['sha256']==entry['sha256'],'SOURCE_HASH_CHANGED: '+entry['path'])
    p=q.safe_path(root,entry['path'])
    if mask: px.binary_mask(p,canvas)
    else:
        image=px.load_rgba(p)
        q.require(image.size==canvas,'All layer source images require one shared full-canvas registration')
    return real


def resource_estimate(canvas, tracks, frame_count):
    """Conservative decoded-buffer estimate, not measured process peak memory."""
    images=set();masks=set()
    for track in tracks:
        q.require(isinstance(track,dict),'Track must be an object')
        for field,bucket in (('keys',images),('clip_masks',masks)):
            entries=track.get(field,[])
            q.require(isinstance(entries,list),'Source list required')
            for entry in entries:
                q.require(isinstance(entry,dict) and isinstance(entry.get('path'),str),'Invalid source entry')
                bucket.add(entry['path'])
    pixels=canvas[0]*canvas[1]
    estimated=pixels*(4*len(images)+len(masks)+12*frame_count+24)
    q.require(estimated<=MAX_ESTIMATED_WORKING_BYTES,'Estimated decoded memory budget exceeded; split the approved motion or reduce source keys')
    return {'estimated_working_bytes':estimated,'limit_bytes':MAX_ESTIMATED_WORKING_BYTES,
            'image_keys':len(images),'mask_keys':len(masks),'scope':'BUFFER_ESTIMATE_NOT_PROCESS_MEASUREMENT'}


def parse(root, spec_path):
    root=Path(root).resolve();data=q.read_json(q.safe_path(root,spec_path))
    q.require(isinstance(data,dict) and data.get('schema')=='petmos.layered/1','Unsupported layered spec')
    supported={'schema','character_id','form','state','geometry','timing_ms','airborne_indices','loop',
        'profile','tracks','review','holds_after'}
    q.require(set(data)<=supported,'Unexpected layered-spec keys')
    for k in ('character_id','form','state'):
        q.require(string(data.get(k)) and q.ID.fullmatch(data[k]),'Invalid '+k)
    px.validate_geometry(data.get('geometry'));canvas=tuple(data['geometry']['canvas'])
    timing=data.get('timing_ms'); q.require(isinstance(timing,list) and 2<=len(timing)<=64 and
        all(type(v) is int and 16<=v<=1000 for v in timing),'Layered animation needs 2..64 positive 16..1000ms durations')
    n=len(timing); q.require(n*canvas[0]*canvas[1]<=40_000_000,'Composited pixel budget exceeded')
    q.require('airborne_indices' in data,'Explicit airborne_indices required')
    air=data['airborne_indices']
    q.require(isinstance(air,list) and len(air)==len(set(air)) and all(type(v) is int and 0<=v<n for v in air),'Bad airborne indices')
    q.require(type(data.get('loop')) is bool,'Explicit loop mode required')
    holds=data.get('holds_after',[])
    q.require(isinstance(holds,list) and len(holds)==len(set(holds)) and
        all(type(v) is int and 0<=v<n-1 for v in holds),'Invalid holds_after')
    profile=data.get('profile')
    q.require(profile in {'basic','expressive'},'Unknown animation profile')
    review=data.get('review')
    q.require(isinstance(review,dict) and review.get('layer_registration_reviewed') is True and
        all(string(review.get(x)) for x in ('reviewer','evidence')),
        'Real layer registration review with evidence required before deterministic composition')
    tracks=data.get('tracks')
    q.require(isinstance(tracks,list) and 1<=len(tracks)<=12,'Expected 1..12 actual layer tracks')
    resource_estimate(canvas,tracks,n)
    names=set();kinds=set();zs=set();by_id={};asset_refs={}
    for t in tracks:
        q.require(isinstance(t,dict) and set(t)<={'id','kind','z','keys','timeline','offsets','follow','clip_masks','mask_timeline','enabled'},'Unknown track fields')
        tid=t.get('id');kind=t.get('kind');z=t.get('z')
        q.require(string(tid) and q.ID.fullmatch(tid) and tid not in names,'Invalid or duplicate track id')
        q.require(kind in KINDS and type(z) is int and 0<=z<=127 and z not in zs,'Invalid or duplicate track z')
        enabled=t.get('enabled')
        if enabled is not None:
            q.require(kind in {'fx','other'} and isinstance(enabled,list) and len(enabled)==n and
                      all(type(v) is bool for v in enabled) and any(enabled),
                      'Enabled flags require optional FX/other track, boolean timeline and at least one active frame')
        keys=t.get('keys');timeline=t.get('timeline');offsets=t.get('offsets')
        q.require(isinstance(keys,list) and 1<=len(keys)<=24,'Layer requires 1..24 actual source images')
        q.require(isinstance(timeline,list) and len(timeline)==n and
            all(type(v) is int and 0<=v<len(keys) for v in timeline),'Explicit per-frame key selection required')
        q.require(isinstance(offsets,list) and len(offsets)==n and all(
            isinstance(v,list) and len(v)==2 and all(type(x) is int and -512<=x<=512 for x in v)
            for v in offsets),'Explicit per-frame offsets required')
        for k in keys: asset_refs[k['path']]=source(root,k,canvas=canvas)
        follow=t.get('follow')
        q.require(follow is None or follow in by_id,'Follow must name an earlier, lower-z layer')
        if follow is not None:q.require(by_id[follow]['z']<z,'Follow target must be below this layer')
        if kind=='coal_base':
            q.require(len(keys)==1 and set(timeline)=={0} and all(v==[0,0] for v in offsets) and not follow,
                      'Coal base must be one unmoving real layer')
        if kind in {'eyes','mouth'}:
            q.require(follow is not None and by_id[follow]['kind']=='body', 'Face channels must follow a body track')
            q.require('clip_masks' in t,'Face layers need supplied alpha clip masks, not imagined masks')
        masks=t.get('clip_masks')
        if masks is not None:
            q.require(isinstance(masks,list) and 1<=len(masks)<=24,'Invalid mask set')
            mt=t.get('mask_timeline')
            q.require(isinstance(mt,list) and len(mt)==n and all(type(v) is int and 0<=v<len(masks) for v in mt),
                      'Explicit mask timeline required')
            for k in masks:asset_refs[k['path']]=source(root,k,mask=True,canvas=canvas)
            if kind=='coal_base':
                q.require(len({masks[i]['sha256'] for i in mt})==1,
                          'Coal base clip mask must remain identical in every frame')
        else:q.require('mask_timeline' not in t,'Mask timeline without masks')
        names.add(tid);kinds.add(kind);zs.add(z);by_id[tid]=t
    q.require('body' in kinds,'Every layered animation needs a real body layer')
    if profile=='expressive':
        q.require(n>=12 and {'eyes','mouth'}<=kinds,'Expressive profile requires 12+ frames and separate eyes/mouth')
        q.require(review.get('body_face_cleared') is True and string(review.get('body_face_clear_evidence')),
                  'Prevent double faces: verify that supplied body artwork has no embedded eyes/mouth')
        for kind in ('body','eyes','mouth'):
            channel=[t for t in tracks if t['kind']==kind]
            q.require(len(channel)==1,'Expressive profile needs exactly one '+kind+' track')
            c=channel[0]
            signatures={(c['keys'][c['timeline'][i]]['sha256'], tuple(c['offsets'][i])) for i in range(n)}
            q.require(len(signatures)>=2,'Motion channel must actually change: '+kind)
    return data,asset_refs


def translated(image, xy, canvas):
    q.require(image.size==canvas,'Registration drift')
    dx,dy=xy
    bbox=image.getchannel('A').getbbox()
    if bbox:
        q.require(bbox[0]+dx>=0 and bbox[1]+dy>=0 and bbox[2]+dx<=canvas[0] and bbox[3]+dy<=canvas[1],
                  'Layer would clip outside canvas: review anchors, do not silently discard pixels')
    output=Image.new('RGBA',canvas,(0,0,0,0));output.paste(image,(dx,dy))
    return output


def translate_mask(mask, xy, canvas):
    dx,dy=xy;out=Image.new('L',canvas,0);out.paste(mask,(dx,dy));return out


def compose(root, spec_path, output_relative, *, target='frames-v1'):
    """Render in staging; publish a complete draft, then register its checkpoint refs."""
    root=Path(root).resolve();q.require(target in bundle.TARGETS,'Unsupported local target')
    spec_ref=q.file_ref(root,spec_path)
    spec,refs=parse(root,spec_path)
    out=q.safe_path(root,output_relative,must_exist=False)
    q.require(not out.exists() and not out.is_symlink(),'Use a new revision; do not overwrite a build')
    bundle.check_layered_build_slot(root,output_relative)
    canvas=tuple(spec['geometry']['canvas']);n=len(spec['timing_ms'])
    out.parent.mkdir(parents=True,exist_ok=True)
    staged=Path(tempfile.mkdtemp(prefix='.layered-draft-',dir=out.parent))
    tracks=sorted(spec['tracks'],key=lambda t:t['z'])
    visual_signatures={t['id']:set() for t in tracks};positions={}
    visible_signatures={t['id']:set() for t in tracks if t['kind'] in {'eyes','mouth'}}
    visible_counts={tid:[] for tid in visible_signatures}
    try:
        layer_imgs={path:px.load_rgba(q.safe_path(root,path)) for path in {r['path'] for t in tracks for r in t['keys']}}
        layer_masks={path:px.binary_mask(q.safe_path(root,path),canvas) for path in {r['path'] for t in tracks for r in t.get('clip_masks',[])}}
        (staged/'frames').mkdir()
        for frame_index in range(n):
            frame=Image.new('RGBA',canvas,(0,0,0,0));frame_offsets={};placed_layers=[]
            for t in tracks:
                parent=t.get('follow');p_off=frame_offsets[parent] if parent else (0,0)
                rel=t['offsets'][frame_index];off=(rel[0]+p_off[0],rel[1]+p_off[1]);frame_offsets[t['id']]=off
                if not t.get('enabled',[True]*n)[frame_index]:
                    visual_signatures[t['id']].add('ABSENT')
                    continue
                key=t['keys'][t['timeline'][frame_index]];placed=translated(layer_imgs[key['path']],off,canvas)
                if 'clip_masks' in t:
                    mask=t['clip_masks'][t['mask_timeline'][frame_index]]
                    clip=translate_mask(layer_masks[mask['path']],p_off,canvas)
                    placed.putalpha(ImageChops.multiply(placed.getchannel('A'),clip))
                q.require(placed.getchannel('A').getbbox() is not None,'Empty layer/feature after registration or clip: '+t['id'])
                # Inherited body motion is not independently animated facial expression.
                local=translated(layer_imgs[key['path']],(rel[0],rel[1]),canvas)
                if 'clip_masks' in t:
                    local_mask=layer_masks[t['clip_masks'][t['mask_timeline'][frame_index]]['path']]
                    local.putalpha(ImageChops.multiply(local.getchannel('A'),local_mask))
                visual_signatures[t['id']].add(q.digest(local.convert('RGBa').convert('RGBA').tobytes()))
                placed_layers.append((t['id'],placed))
                frame=Image.alpha_composite(frame,placed)
            for t in tracks:
                if t['id'] not in visible_signatures:continue
                # Leave-one-track-out contribution measures what survives all z layers.
                without=Image.new('RGBA',canvas,(0,0,0,0))
                for tid,image in placed_layers:
                    if tid!=t['id']:without=Image.alpha_composite(without,image)
                changed=px.changed_mask(frame,without)
                visible_counts[t['id']].append(changed.histogram()[255])
                if spec['profile']=='expressive':
                    q.require(changed.getbbox() is not None,'Facial layer fully occluded in final composite: '+t['id'])
                own=dict(placed_layers)[t['id']].copy()
                own.putalpha(ImageChops.multiply(own.getchannel('A'),changed))
                parent_offset=frame_offsets[t['follow']]
                local_visible=translated(own,(-parent_offset[0],-parent_offset[1]),canvas)
                visible_signatures[t['id']].add(q.digest(local_visible.convert('RGBa').convert('RGBA').tobytes()))
            frame.save(staged/'frames'/f'frame_{frame_index+1:03d}.png','PNG')
            positions[frame_index+1]={k:list(v) for k,v in frame_offsets.items()}
        for t in tracks:
            if t['kind']=='coal_base':
                q.require(len(visual_signatures[t['id']])==1,'Coal base pixels changed during composition')
        if spec['profile']=='expressive':
            for t in tracks:
                if t['kind'] in {'body','eyes','mouth'}:
                    q.require(len(visual_signatures[t['id']])>=2,'Channel has no actual pixel variation: '+t['id'])
            for tid,signatures in visible_signatures.items():
                q.require(len(signatures)>=2,'Facial variation hidden by later layers: '+tid)
        framepaths=sorted((staged/'frames').glob('frame_*.png'))
        geom=px.inspect_sequence(framepaths,spec['geometry'],spec['timing_ms'],spec['airborne_indices'])
        q.require(geom['ok'],'Composited frames failed geometry QA; '+str([f['checks'] for f in geom['frames'] if not f['ok']][:3]))
        temporal=imp.temporal_diagnostics(framepaths,spec.get('holds_after',[]),loop=spec['loop'])
        q.require(temporal['ok'],'Repeated frames lack explicitly declared holds')
        frames=[p.relative_to(root).as_posix() for p in framepaths]
        character={'schema_version':1,'character_id':spec['character_id'],'display_name':spec['character_id'],
            'forms':[{'id':spec['form']}],'geometry':spec['geometry'],'states':[
            {'id':spec['state'],'form':spec['form'],'frames':frames,'timing_ms':spec['timing_ms'],
             'airborne_indices':spec['airborne_indices'],'loop':spec['loop']}],
            'behavior_notes':['Editable source layers included; desktop runtime integration NOT_RUN.']}
        q.atomic_json(staged/'character.json',character)
        qa={'schema':'petmos.layered-qa/1','status':'TECHNICAL_PASS_VISUAL_NOT_RUN',
            'source_spec':spec_ref,'source_assets':list(refs.values()),'resource_estimate':resource_estimate(canvas,tracks,n),
            'track_frames':{t['id']:len(visual_signatures[t['id']]) for t in tracks},
            'layer_offsets':positions,'geometry':geom,'temporal':temporal,
            'visible_track_frames':{tid:len(values) for tid,values in visible_signatures.items()},
            'visible_contribution_pixels':visible_counts,
            'visibility_scope':'VISIBLE_PIXEL_CONTRIBUTION_NOT_PERCEPTUAL_QUALITY',
            'actual_motion_quality':'NOT_RUN','actual_face_alignment':'NOT_RUN','target_runtime':'NOT_RUN'}
        q.atomic_json(staged/'layered-qa.json',qa)
        draft=staged/'draft'
        preview=bundle.make_preview(root,(staged/'character.json').relative_to(root).as_posix(),target,draft)
        # Rebase run-local provenance before indexing; pixels and timing are unchanged.
        final_frames=[(out/'frames'/p.name).relative_to(root).as_posix() for p in framepaths]
        character['states'][0]['frames']=final_frames
        q.atomic_json(staged/'character.json',character)
        manifest=q.read_json(draft/'petmos.animation.json')
        for f,path in zip(manifest['states'][0]['frames'],final_frames):f['source']['path']=path
        q.atomic_json(draft/'petmos.animation.json',manifest)
        (draft/'source-layers').mkdir();exported_paths={}
        for path,ref in refs.items():
            relative='source-layers/'+ref['sha256']+'/'+Path(path).name
            p=draft/relative;p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(q.safe_path(root,path).read_bytes());exported_paths[path]=relative
        portable=json.loads(json.dumps(spec))
        for track in portable['tracks']:
            for field in ('keys','clip_masks'):
                for ref in track.get(field,[]):ref['path']=exported_paths[ref['path']]
        q.atomic_json(draft/'layered-spec.json',portable)
        (draft/'original-layered-spec.json').write_bytes(q.safe_path(root,spec_path).read_bytes())
        q.atomic_json(draft/'layered-provenance.json',{'schema':'petmos.layered-source-provenance/1',
            'source_spec':spec_ref,'assets':list(refs.values()),'exported_paths':exported_paths,
            'profile':spec['profile'],'track_kinds':[t['kind'] for t in tracks],
            'source_review':spec['review'],'visual_layer_alignment':'NOT_RUN','runtime_acceptance':'NOT_RUN'})
        q.atomic_json(draft/'temporal-qa.json',temporal)
        q.atomic_json(draft/'layered-qa.json',qa)
        index={'schema':'petmos.package-index/1','status':'DRAFT','files':[
            q.file_ref(draft,p.relative_to(draft).as_posix()) for p in sorted(draft.rglob('*'))
            if p.is_file() and p.name!='package-index.json']}
        q.atomic_json(draft/'package-index.json',index)
        archive=staged/'DRAFT-layered-animation.zip'
        zip_result=bundle.zip_new(archive,[(p.relative_to(draft).as_posix(),p.read_bytes())
            for p in sorted(draft.rglob('*')) if p.is_file()])
        bundle.validate_draft(draft,archive)
        for path,ref in refs.items():q.require(q.file_ref(root,path)==ref,'Source changed during render')
        q.require(q.file_ref(root,spec_path)==spec_ref,'Spec changed during render')
        q.require(not out.exists() and not out.is_symlink(),'Destination appeared during render; do not overwrite')
        staged.rename(out)
    finally:
        if staged.exists():shutil.rmtree(staged)
    bundle.record_layered_build(root,spec_path,output_relative)
    zip_result['path']=str(out/'DRAFT-layered-animation.zip')
    return {'status':'DRAFT_LAYERED_ANIMATION','character_id':spec['character_id'],
        'state':spec['state'],'frames':n,'tracks':len(tracks),'profile':spec['profile'],
        'preview':str(out/'draft/preview.html'),'contact':str(out/'draft/contact-sheet.png'),
        'zip':zip_result,'geometry_ok':preview['geometry_ok'],'temporal_ok':temporal['ok'],
        'actual_motion_quality':'NOT_RUN','user_approval':'NOT_RUN'}


def next_action(root, spec_path, output_relative):
    """Read-only continuation. Never silently regenerate or duplicate a finished draft."""
    import zipfile
    root=Path(root).resolve()
    out=q.safe_path(root,output_relative,must_exist=False)
    if out.exists():
        draft=out/'draft'
        archive=q.safe_path(out,'DRAFT-layered-animation.zip')
        bundle.validate_draft(draft,archive)
        saved=q.safe_path(draft,'original-layered-spec.json' if (draft/'original-layered-spec.json').exists() else 'layered-spec.json')
        q.require(saved.read_bytes()==q.safe_path(root,spec_path).read_bytes(),
                  'Saved layered draft came from a different spec revision')
        return {'status':'DELIVER_EXISTING_LAYERED_DRAFT','preview':str(q.safe_path(draft,'preview.html')),
                'zip':str(archive),'new_generation':False,'source_art_required':False,
                'approval':'NOT_RUN'}
    try:
        data,refs=parse(root,spec_path)
    except (ValueError,TypeError,KeyError,OSError) as exc:
        return {'status':'BLOCKED_NEEDS_SOURCE_OR_REVIEW','reason':str(exc),
                'new_generation':False,'instruction':'Inspect existing files, acquire only a genuinely missing layer; never generate an all-stage atlas.'}
    return {'status':'RENDER_REGISTERED_LAYERED_ASSETS','frame_count':len(data['timing_ms']),
            'source_count':len(refs),'new_generation':False,'approval':'NOT_RUN'}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    check=sub.add_parser('check');check.add_argument('run',type=Path);check.add_argument('--spec',required=True)
    render=sub.add_parser('render');render.add_argument('run',type=Path);render.add_argument('--spec',required=True)
    render.add_argument('--output',required=True);render.add_argument('--target',choices=sorted(bundle.TARGETS),default='frames-v1')
    nxt=sub.add_parser('next');nxt.add_argument('run',type=Path);nxt.add_argument('--spec',required=True);nxt.add_argument('--output',required=True)
    a=p.parse_args()
    try:
        if a.command=='check':
            data,assets=parse(a.run,a.spec)
            result={'status':'INPUTS_READY','source_count':len(assets),'frame_count':len(data['timing_ms']),
                    'profile':data['profile'],'approval':'NOT_RUN'}
        elif a.command=='next':result=next_action(a.run,a.spec,a.output)
        else:result=compose(a.run,a.spec,a.output,target=a.target)
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(json.dumps({'status':'BLOCKED','reason':str(e)},ensure_ascii=False));return 2

if __name__=='__main__':raise SystemExit(main())
