"""Validate an explicit vidMOS production brief, not unstructured human intent.
No network, inference model, rendering, or publishing. Stdlib only.
"""
import argparse, json, math, sys
from pathlib import Path
OPERATIONS={'edit_original','hybrid','generate','motion_design','packaging','prompt','review'}
RATIOS={'9:16','16:9','1:1','4:5'}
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

def need(ok, message):
    if not ok: raise ValueError(message)
def finite(v): return type(v) in (int,float) and math.isfinite(v)
def text(v): return isinstance(v,str) and bool(v.strip())
def validate(d):
    need(isinstance(d,dict),'brief must be an object')
    allowed={'schema_version','project_id','goal','audience','desired_response','operation','aspect_ratio','duration_s','constraints','assumptions','questions','assets','facts','claims','shots','story_mode','locks','changes','reference_transfers','style','execution','release','metadata','rights'}
    need(not set(d)-allowed,'unknown brief option; put contextual data in metadata')
    need(type(d.get('schema_version')) is int and d['schema_version']==1,'unsupported schema_version')
    for k in ('project_id','goal','audience','desired_response'):
        need(text(d.get(k)),f'missing {k}')
    need(d.get('operation') in OPERATIONS,'invalid operation')
    need(d.get('aspect_ratio') in RATIOS,'invalid aspect_ratio')
    need(finite(d.get('duration_s')) and 0<d['duration_s']<=600,'duration_s must be 0..600 seconds')
    need(isinstance(d.get('constraints'),list) and all(text(x) for x in d['constraints']),'constraints must be strings')
    need(isinstance(d.get('assumptions'),list),'assumptions must be explicit')
    need(isinstance(d.get('questions'),list) and all(text(x) for x in d['questions']),'questions must be strings')
    if 'rights' in d:need(isinstance(d['rights'],(str,dict)),'rights must be a declared string or object')
    validate_facts(d)
    validate_story(d)
    validate_locks(d)
    validate_execution(d)
    validate_release(d)
    return {'status':'VALIDATED_DECLARED_CONTRACT','understood_user_intent':'NOT_MEASURED','media_quality':'NOT_MEASURED'}
def validate_facts(d):
    assets=d.get('assets',[]);facts=d.get('facts',[]);claims=d.get('claims',[])
    need(all(isinstance(v,list) for v in (assets,facts,claims)),'assets/facts/claims must be arrays')
    need(all(isinstance(a,dict) and text(a.get('id')) for a in assets),'asset IDs required')
    ids={a['id'] for a in assets};need(len(ids)==len(assets),'duplicate asset IDs')
    fmap={};seen={}
    for f in facts:
        need(isinstance(f,dict) and text(f.get('id')) and text(f.get('text')),'fact ID and text required')
        need(f['id'] not in fmap,'duplicate fact ID');fmap[f['id']]=f
        need(f.get('status') in {'user_provided','primary_confirmed','visible_in_source','unverified'},'invalid fact status')
        need(text(f.get('source')),'fact evidence source required; use an explicit UNKNOWN description when unavailable')
        need(f.get('scope') in {'asset','person','product','event'},'fact scope required')
        if f['scope']=='asset':
            need(f.get('asset_id') in ids,'asset fact must bind an asset')
            if 'predicate' in f and 'value' in f:
                key=(f['asset_id'],f['predicate'])
                need(key not in seen or seen[key]==f['value'],'conflicting asset facts require resolution')
                seen[key]=f['value']
    for c in claims:
        need(isinstance(c,dict) and c.get('fact_id') in fmap,'claim lacks a fact')
        f=fmap[c['fact_id']]
        need(c.get('scope')==f['scope'],'claim changes fact scope')
        if f['scope']=='asset':need(c.get('asset_id')==f['asset_id'],'claim changes asset binding')
        need(not (c.get('present_as_confirmed') and f['status']!='primary_confirmed' and f['status']!='visible_in_source'),'unverified/user-provided fact cannot be promoted to confirmed')
def validate_story(d):
    shots=d.get('shots',[]);need(isinstance(shots,list) and len(shots)<=120,'shots must be a bounded array')
    mode=d.get('story_mode','linear');need(mode in {'linear','nonlinear','proof_chronological','loop'},'invalid story mode')
    ids=set();ends={};assets={a['id'] for a in d.get('assets',[])}
    for s in shots:
        need(isinstance(s,dict) and text(s.get('id')) and s['id'] not in ids,'missing/duplicate shot ID');ids.add(s['id'])
        need(text(s.get('story_job')),'shot needs a story job')
        need(finite(s.get('duration_s')) and s['duration_s']>0,'invalid shot duration')
        need(s.get('role') in {'chronological','replay','teaser','generated','graphic'},'shot role required')
        if s['role'] in {'replay','teaser'}:need(text(s.get('reason')),'replay/teaser requires intent')
        if 'asset_id' in s:
            need(s['asset_id'] in assets,'shot asset missing')
            start=s.get('source_in_s',0);speed=s.get('speed',1)
            need(finite(start) and start>=0 and finite(speed) and speed>0,'invalid source timing')
            if mode=='proof_chronological' and s['role']=='chronological':
                need(start>=ends.get(s['asset_id'],0)-0.001,'unmarked repeat or time reversal in proof sequence')
                ends[s['asset_id']]=start+s['duration_s']*speed
    if shots:need(sum(s['duration_s'] for s in shots)<=d['duration_s']+0.1,'shots exceed declared running time')
def validate_locks(d):
    assets={a['id']:a for a in d.get('assets',[])};locks=d.get('locks',[]);changes=d.get('changes',[])
    need(isinstance(locks,list) and isinstance(changes,list),'locks/changes must be arrays')
    locked=set()
    for l in locks:
        need(isinstance(l,dict) and l.get('asset_id') in assets and text(l.get('dimension')),'invalid lock')
        locked.add((l['asset_id'],l['dimension']))
    for c in changes:
        need(isinstance(c,dict) and c.get('asset_id') in assets and text(c.get('dimension')) and text(c.get('description')),'invalid change')
        if (c['asset_id'],c['dimension']) in locked:need(text(c.get('approval_ref')),'locked change needs a recorded owner approval reference')
    for r in d.get('reference_transfers',[]):
        need(isinstance(r,dict) and r.get('asset_id') in assets,'invalid reference transfer')
        a=assets[r['asset_id']]
        need(r.get('target_role') in a.get('roles',[]),'reference role cannot be silently promoted')
    style=d.get('style',{});need(isinstance(style,dict),'style must be an object')
    for k in ('energy','density'):
        if k in style:need(finite(style[k]) and 0<=style[k]<=10,'style energy/density must be 0..10')
def route(d, capabilities):
    # capabilities are observations supplied by the host, never entitlements.
    op=d.get('operation')
    if op in {'prompt','review','packaging'}:return 'text_only'
    if op=='edit_original':return 'local_edit' if capabilities.get('ffmpeg') is True else 'asset_bound_handoff'
    if op=='motion_design':return 'motion_renderer' if any(capabilities.get(k) is True for k in ('remotion','hyperframes')) else 'asset_bound_handoff'
    if op in {'generate','hybrid'}:return 'generation_with_review' if capabilities.get('video_generator') is True else 'asset_bound_handoff'
    return 'asset_bound_handoff'
def validate_execution(d):
    e=d.get('execution',{});need(isinstance(e,dict),'execution must be an object')
    for k in ('execute_now','remote','budget_approved','upload_approved','publish_approved','publish_now'):
        if k in e:need(type(e[k]) is bool,'execution flags must be boolean')
    if e.get('execute_now') and e.get('remote'):
        need(e.get('upload_approved') is True,'remote upload not authorized')
        need(e.get('budget_approved') is True and finite(e.get('estimated_cost')) and e['estimated_cost']>=0,'remote spend requires known exposure and approval')
        need(text(e.get('tool_observation')),'remote execution needs an observed callable tool')
    need(e.get('publish_now') is not True or e.get('publish_approved','publish_now') is True,'publication is separate authorization')
def validate_release(d):
    r=d.get('release',{'status':'draft'});need(isinstance(r,dict),'release must be an object')
    need(r.get('status') in {'draft','hold','approved','delivered'},'invalid release status')
    if r['status'] in {'approved','delivered'}:
        need(r.get('rights_status')=='cleared','release needs declared rights clearance')
        need(r.get('picture_review')=='full','release needs full picture review')
        need(r.get('audio_review')=='full' or (r.get('audio_review')=='not_applicable' and r.get('silent_intent') is True),'release needs audio review or explicit intentional silence')
        need(text(r.get('approval_ref')),'release needs actual approval reference')
        need(isinstance(r.get('evidence'),list) and bool(r['evidence']) and all(text(x) for x in r['evidence']),'release needs evidence references')
    if r['status']=='delivered':need(text(r.get('recipient_confirmation')),'recipient confirmation required for delivered status')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('brief');a=p.parse_args()
    try:
        path=Path(a.brief);need(path.stat().st_size<=2_000_000,'brief exceeds 2 MB')
        d=strict_json(path.read_text('utf-8'));print(json.dumps(validate(d),indent=2));return 0
    except (ValueError,TypeError,OSError,KeyError) as e:
        print(json.dumps({'status':'FAIL','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
