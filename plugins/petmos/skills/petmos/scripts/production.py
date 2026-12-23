"""petMOS current-shot preparation and file-backed continuation, rc.5.

Local helpers only. Native image calls are NOT intercepted. Review statements
are supplied by the host; hashes establish integrity, not truth or approval.
"""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path
from PIL import Image


def sibling(name):
    spec = importlib.util.spec_from_file_location('petmos_' + name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


q = sibling('queue')
px = sibling('pixels')
FORBID = {'text', 'labels', 'poster', 'infographic', 'UI', 'logos', 'additional_stages'}
LAYER_ROLES = {
    'eyes': 'EYE LAYER ONLY: both eyes as one aligned expression group. No mouth, flame body or coal bed.',
    'mouth': 'MOUTH LAYER ONLY: one isolated mouth expression. No eyes, flame body or coal bed.',
    'body': 'FACE-FREE BODY LAYER ONLY: the character body/flame without eyes, mouth, coal bed or detached FX.',
    'coal_base': 'COAL BASE LAYER ONLY: the coal bed without character, eyes, mouth or flame.',
    'fx': 'FX LAYER ONLY: the requested isolated effect, without character, eyes, mouth or coal bed.',
}



def digest(value):
    return q.digest(q.canonical(value))


def text(value):
    return isinstance(value, str) and bool(value.strip())


def new_json(root, relative, data):
    path = q.safe_path(root, relative, must_exist=False)
    q.require(not path.exists(), 'Use a new revision: ' + relative)
    q.atomic_json(path, data)
    return q.file_ref(root, relative)


def contract(run, job_id):
    spec = run.specs()[job_id]
    c = spec.get('artifact_contract')
    q.require(isinstance(c, dict) and c.get('schema') == 'petmos.shot/2',
              'CONTRACT_REQUIRED: old runs remain readable; adopt an explicit current shot before new generation')
    allowed = {'schema','artifact_type','identity_mode','character','form','state','poses',
               'subjects_per_pose','forms_in_job','request_text','appearance','style','beats',
               'invariants','layout','background','forbid','source_canvas','min_pose_px',
               'gutter_px','references','new_identity_evidence','deliverable','final_geometry',
               'timing_ms','airborne_indices','loop','holds_after','pixel_lock','layer_role'}
    q.require(set(c) <= allowed, 'Unsupported shot fields: '+str(sorted(set(c)-allowed)))
    for key in ('character', 'form', 'state'):
        q.require(text(c.get(key)) and q.ID.fullmatch(c[key]), 'Invalid shot ' + key)
    q.require(c['character'] == run.data['plan']['character_id'], 'Wrong shot character')
    q.require(c.get('artifact_type') in {'master', 'source_strip', 'layer_source'}, 'Unsupported source artifact type')
    q.require(c.get('identity_mode') in {'new', 'existing'}, 'Specify new or existing identity')
    for key in ('request_text', 'appearance', 'style'):
        q.require(text(c.get(key)) and len(c[key]) <= 8000, 'Missing/oversized ' + key)
    q.require(type(c.get('poses')) is int and 1 <= c['poses'] <= 8, 'Invalid pose count')
    q.require(type(c.get('subjects_per_pose')) is int and c['subjects_per_pose'] == 1, 'One subject per pose')
    q.require(c.get('forms_in_job') == [c['form']], 'One form per shot')
    if c['artifact_type'] == 'layer_source':
        q.require(isinstance(c.get('layer_role'), str) and c['layer_role'] in LAYER_ROLES, 'Isolated layer needs a supported layer_role')
        q.require(c['identity_mode'] == 'existing', 'Establish the new look before generating an isolated layer')
        q.require(c.get('deliverable') == 'source', 'A layer source is not a finished animation')
        q.require(not ({'final_geometry','timing_ms','airborne_indices','loop','holds_after','pixel_lock'} & set(c)),
                  'Layer-source shot must not contain final animation fields; retain those in the layered spec')
        expected_layout = 'single_subject' if c['poses'] == 1 else 'single_horizontal_row'
        q.require(c.get('layout') == expected_layout, 'Layer-source layout must match pose count')
    else:
        q.require('layer_role' not in c, 'layer_role is exclusive to an isolated layer_source')
    if c['artifact_type'] == 'master':
        q.require(c['poses'] == 1 and c.get('layout') == 'single_subject', 'Master is exactly one subject')
    elif c['artifact_type'] == 'source_strip':
        q.require(2 <= c['poses'] <= 8 and c.get('layout') == 'single_horizontal_row', 'Strip is one coherent row')
    q.require(c.get('background') == 'transparent', 'This asset pathway requires transparent source art')
    f = c.get('forbid')
    q.require(isinstance(f, list) and all(text(x) for x in f) and FORBID <= set(f), 'Missing production exclusions')
    for key in ('invariants', 'beats'):
        q.require(isinstance(c.get(key), list) and c[key] and all(text(x) for x in c[key]), 'Missing ' + key)
    q.require(len(c['beats']) == c['poses'], 'One beat per pose')
    canvas, detail, gap = c.get('source_canvas'), c.get('min_pose_px'), c.get('gutter_px')
    for pair in (canvas, detail):
        q.require(isinstance(pair, list) and len(pair) == 2 and all(type(v) is int and 1 <= v <= 8192 for v in pair), 'Invalid source geometry')
    q.require(canvas[0] * canvas[1] <= px.MAX_PIXELS and type(gap) is int and gap >= 1, 'Invalid pixel/spacing budget')
    q.require((canvas[0] - (c['poses'] + 1) * gap) // c['poses'] >= detail[0]
              and canvas[1] - 2 * gap >= detail[1], 'Source packing cannot provide the declared detail')
    roles = c.get('references')
    q.require(isinstance(roles, list), 'Reference roles required')
    assets = {a['id']: a for a in run.data['plan']['assets']}
    resolved = []
    for ref in roles:
        q.require(isinstance(ref, dict) and ref.get('role') in {'identity', 'style', 'motion', 'fixed_base', 'edit_mask'}, 'Invalid reference role')
        aid, jid = ref.get('asset_id'), ref.get('job_id')
        q.require((aid is None) != (jid is None), 'Reference must name exactly one source')
        if aid is not None:
            q.require(aid in spec['requires_assets'], 'Reference not declared in requires_assets')
            a = assets[aid]
            q.require(a['policy'] != 'TRANSFORM_ONLY', 'Use deterministic transforms for a TRANSFORM_ONLY source; do not generate a derivative')
            fr = q.file_ref(run.root, a['path'])
            q.require(fr['sha256'] == a['sha256'], 'Reference hash changed')
            refs = [fr]
        else:
            q.require(jid in spec['depends_on'] and run.data['jobs'][jid]['status'] == 'ACCEPTED', 'Reference parent is not accepted')
            refs = run.data['jobs'][jid]['outputs']
        for fr in refs:
            p = q.safe_path(run.root, fr['path'])
            q.require(q.file_ref(run.root, fr['path']) == fr, 'Reference bytes changed')
            with Image.open(p) as im:
                q.require(im.width * im.height <= px.MAX_PIXELS and getattr(im, 'n_frames', 1) == 1, 'Reference image limit')
                im.load()
            resolved.append({**fr, 'role': ref['role']})
    q.require({r.get('asset_id') for r in roles if r.get('asset_id') is not None} == set(spec['requires_assets']), 'Give every referenced asset an explicit role')
    q.require({r.get('job_id') for r in roles if r.get('job_id') is not None} == set(spec['depends_on']), 'Give every reference parent a role')
    if c['identity_mode'] == 'existing':
        q.require(any(r['role'] == 'identity' for r in resolved), 'Existing identity needs actual approved artwork')
    else:
        q.require(text(c.get('new_identity_evidence')) and spec.get('user_gate') is True, 'New identity needs actual mandate and a look approval gate')
    lock = c.get('pixel_lock')
    if lock is not None:
        q.require(isinstance(lock,dict) and set(lock)=={'source_asset','mask_asset'},'Invalid pixel lock')
        q.require(c.get('deliverable')=='animation','Pixel-lock composition is an animation-output operation')
        for key,role in [('source_asset','fixed_base'),('mask_asset','edit_mask')]:
            q.require(lock[key] in spec['requires_assets'] and any(r.get('asset_id')==lock[key] and r.get('role')==role for r in roles),'Pixel lock needs supplied base and edit mask with explicit roles')
        base = px.load_rgba(q.safe_path(run.root,assets[lock['source_asset']]['path']))
        q.require(list(base.size)==c.get('final_geometry',{}).get('canvas'),'Pixel lock base must match final registration')
        px.binary_mask(q.safe_path(run.root,assets[lock['mask_asset']]['path']),base.size)
    q.require(spec['outputs'] == 1, 'One current-shot image per job; add distinct jobs for additional outputs')
    q.require(c.get('deliverable') in {'source', 'animation'}, 'Specify source or animation deliverable')
    if c['deliverable'] == 'animation':
        q.require(c['artifact_type'] == 'source_strip', 'Animation needs a source strip, not a still master')
        px.validate_geometry(c.get('final_geometry'))
        timing=c.get('timing_ms'); air=c.get('airborne_indices')
        q.require(isinstance(timing,list) and len(timing)==c['poses'] and all(type(v) is int and 1<=v<=60000 for v in timing),'One valid duration per final frame')
        q.require(isinstance(air,list) and len(set(air))==len(air) and all(type(v) is int and 0<=v<c['poses'] for v in air),'Explicit airborne indices required')
        q.require(type(c.get('loop')) is bool, 'Explicit playback loop flag required')
        holds = c.get('holds_after',[])
        q.require(isinstance(holds,list) and len(set(holds))==len(holds) and all(type(i) is int and 0<=i<c['poses']-1 for i in holds),'Invalid declared hold indices')
    return c, resolved


def ticket(run, job_id):
    c, refs = contract(run, job_id)
    spec, state = run.specs()[job_id], run.data['jobs'][job_id]
    layout = 'one isolated full character' if c['artifact_type'] == 'master' else f"{c['poses']} separate poses of the SAME character in one horizontal row"
    if c['artifact_type'] == 'layer_source':
        layout = ('one isolated layer element' if c['poses'] == 1 else
                  f"{c['poses']} isolated expression/effect groups of ONE layer in a horizontal row")
        layout += '. ' + LAYER_ROLES[c['layer_role']]
    shot = (f"Produce only {layout}: {c['character']}, {c['form']}, {c['state']}. "
            f"Appearance: {c['appearance']}. Style: {c['style']}. "
            f"Motion: {'; '.join(c['beats'])}. Preserve: {'; '.join(c['invariants'])}. "
            f"Transparent background; generous empty gutters and outer padding. "
            f"Exclude: {', '.join(sorted(c['forbid']))}. No written words or visible guides. "
            "References define their stated role only; a style board is not a layout to reproduce.")
    return {'schema': 'petmos.dispatch-ticket/1', 'job_id': job_id,
            'attempt': state['attempts'] + 1, 'plan_sha256': run.data['plan_sha256'],
            'contract_sha256': digest(c), 'job_sha256': digest(spec),
            'request_text': c['request_text'], 'shot_text': shot, 'references': refs,
            'retry_strategy': state.get('retry_strategy'),
            'boundary': 'LOCAL_PREPARATION_ONLY; native call not intercepted, context not isolated; semantic review required'}


def prepared_path(run, job_id):
    return f"dispatch/{job_id}-attempt-{run.data['jobs'][job_id]['attempts'] + 1}.json"


def prepare(root, job_id):
    run = q.Run.load(Path(root))
    q.require(run.data['jobs'][job_id]['status'] in {'PENDING', 'STALE'}, 'Inspect existing output before preparing a new shot')
    t = ticket(run, job_id)
    p = prepared_path(run, job_id)
    if (run.root / p).exists():
        q.require(q.read_json(q.safe_path(run.root, p)) == t, 'Prepared shot changed; do not overwrite history')
        ref = q.file_ref(run.root, p)
    else:
        ref = new_json(run.root, p, t)
    return {'status': 'NEEDS_SEMANTIC_REVIEW', 'ticket': ref, **t}


def verify_dispatch(run, job_id):
    # Called by Run.reserve before ANY budget/status mutation.
    expected = ticket(run, job_id)
    rel = prepared_path(run, job_id)
    t = q.read_json(q.safe_path(run.root, rel))
    q.require(t == expected, 'Prepared ticket is stale')
    review_path = rel[:-5] + '.review.json'
    review = q.read_json(q.safe_path(run.root, review_path))
    q.require(review.get('ticket') == q.file_ref(run.root, rel), 'Semantic review is stale/unbound')
    q.require(review.get('matches_user_request') is True and all(text(review.get(k)) for k in ('reviewer', 'evidence')),
              'Review current shot against original request; structure is not semantic approval')
    return {'ticket': q.file_ref(run.root, rel), 'review': q.file_ref(run.root, review_path)}


def measure_source(run, job_id, empty_regions=None):
    c, _ = contract(run, job_id)
    outputs = run.data['jobs'][job_id]['outputs']
    q.require(len(outputs) == 1, 'One actual source image required')
    q.require(q.file_ref(run.root,outputs[0]['path'])==outputs[0], 'Measured output bytes have changed; reconcile before measurement')
    im = px.load_rgba(q.safe_path(run.root, outputs[0]['path']))
    a = im.getchannel('A'); hist = a.histogram()
    checks = {'rgba': True, 'contains_clear_pixels': hist[0] > 0,
              'nonempty': sum(hist[1:]) > 0,
              'source_resolution': im.width >= c['source_canvas'][0] and im.height >= c['source_canvas'][1]}
    regions = []
    for box in empty_regions or []:
        q.require(isinstance(box, list) and len(box) == 4 and all(type(v) is int for v in box), 'Integer empty-space rectangles required')
        x0, y0, x1, y1 = box
        q.require(0 <= x0 < x1 <= im.width and 0 <= y0 < y1 <= im.height, 'Empty-space rectangle outside image')
        count = sum(a.crop(tuple(box)).histogram()[1:])
        regions.append({'box': box, 'nonzero_alpha_pixels': count})
    if regions:
        checks['declared_empty_space'] = all(r['nonzero_alpha_pixels'] == 0 for r in regions)
    return {'ok': all(checks.values()), 'scope': 'MEASURED_SOURCE_PIXELS_ONLY',
            'checks': checks, 'outputs': outputs, 'contract_sha256': digest(c),
            'size': list(im.size), 'alpha_extrema': list(a.getextrema()), 'empty_regions': regions,
            'semantic_classification': 'HOST_VISUAL_REVIEW_REQUIRED',
            'alpha_provenance': 'NOT_PROVEN_BY_CHANNEL_EXISTENCE'}


def validate_gap_evidence(contract_data, observed_size, rectangles):
    """Require independently spaced, meaningful transparent gutters for strips.

    This checks declared regions, NOT whether poses are artistically correct.
    Crop-map extraction separately checks the registered image pixels.
    """
    if contract_data['artifact_type'] not in {'source_strip','layer_source'} or contract_data['poses'] < 2:
        return
    q.require(isinstance(rectangles, list), 'Strip requires measured empty gutters')
    width, height = observed_size
    gap = contract_data['gutter_px']
    min_height = max(1, contract_data['min_pose_px'][1] // 2)
    valid = []
    for rect in rectangles:
        q.require(isinstance(rect,list) and len(rect)==4 and all(type(v) is int for v in rect), 'Invalid empty gutter')
        x0,y0,x1,y1=rect
        if x0>0 and x1<width and x1-x0>=gap and y1-y0>=min_height:
            valid.append((x0,x1))
    valid.sort()
    q.require(len(valid)>=contract_data['poses']-1, 'Insufficient meaningful internal gutters for requested poses')
    q.require(all(a[1]<=b[0] for a,b in zip(valid, valid[1:])), 'Gutter evidence overlaps; use distinct transparent columns')
    q.require(all(b[0]-a[0]>=contract_data['min_pose_px'][0]//2 for a,b in zip(valid, valid[1:])), 'Gutter evidence too clustered to separate the poses')


def verify_source_acceptance(run, job_id, qa):
    c, _ = contract(run, job_id)
    q.require(qa.get('contract_sha256') == digest(c), 'Output review has stale/wrong contract')
    observed = qa.get('observed')
    q.require(isinstance(observed, dict), 'Concrete observed artifact fields required')
    for key in ('artifact_type', 'character', 'form', 'state', 'poses'):
        q.require(observed.get(key) == c[key], 'Observed artifact contradicts current shot: ' + key)
    q.require(type(observed.get('poses')) is int and observed.get('forbidden_present') == [], 'Forbidden content or incomplete observation')
    if c['artifact_type'] == 'layer_source':
        q.require(observed.get('layer_role') == c['layer_role'] and observed.get('layer_isolated') is True,
                  'Observed artwork is not the requested isolated layer')
        q.require(text(observed.get('layer_evidence')), 'Record actual visual evidence for layer isolation')
        if c['layer_role'] == 'body':
            q.require(observed.get('body_face_cleared') is True, 'Body-layer artwork still has an embedded face')
    measured = measure_source(run, job_id, qa.get('empty_regions'))
    validate_gap_evidence(c, measured['size'], qa.get('empty_regions'))
    q.require(measured['ok'], 'Actual source pixels failed: ' + str(measured['checks']))
    tr = q.read_json(q.safe_path(run.root, qa['technical_report']))
    q.require(tr == measured, 'Technical source report must equal the recomputed measurement')
    return measured


def adopt_contract(root, job_id, contract_path, evidence):
    run = q.Run.load(Path(root)); spec = run.specs()[job_id]
    q.require('artifact_contract' not in spec, 'Do not rewrite an existing contract; add a scoped new job/run')
    q.require(not any(j['status'] == 'RESERVED' for j in run.data['jobs'].values()), 'Reconcile outstanding calls before adopting a contract')
    q.require(text(evidence), 'Actual scope decision required')
    c = q.read_json(q.safe_path(run.root, contract_path))
    old = run.data['plan_sha256']; old_plan = run.data['plan']
    from copy import deepcopy
    new_plan = deepcopy(old_plan)
    for j in new_plan['jobs']:
        if j['id'] == job_id: j['artifact_contract'] = c
    run.data['plan'] = new_plan
    contract(run, job_id)  # validates real files before changing saved state
    history = f'plan-history/{old}.json'
    if not (run.root / history).exists(): new_json(run.root, history, old_plan)
    run.data['plan_sha256'] = digest(new_plan)
    run.data.setdefault('contract_adoptions', []).append({'job_id': job_id, 'previous_plan': q.file_ref(run.root, history), 'evidence': evidence})
    if run.data['jobs'][job_id]['status']=='ACCEPTED':
        old_acceptance=run.attempt_record(job_id).pop('acceptance')
        run.attempt_record(job_id).setdefault('prior_acceptances',[]).append(old_acceptance)
        run.data['jobs'][job_id].update(status='GENERATED',qa=None,technical_report=None)
    run.save()
    return {'status': 'CONTRACT_ADOPTED', 'total_spent': run.data['total_spent'], 'history': history}


def next_action(root, mode='run', *, layered_spec=None, layered_output=None):
    root = Path(root).resolve()
    q.require(mode in {'run', 'review', 'stop'}, 'Invalid operation')
    if mode == 'stop': return {'action': 'STOP', 'writes': False}
    if layered_spec is not None or layered_output is not None:
        q.require(text(layered_spec) and text(layered_output),'Layered next needs both spec and output paths')
        if mode=='review':return {'action':'INSPECT_LAYERED_ONLY','writes':False,'new_generation':False}
        if (root/'queue.json').exists():
            pending=q.Run.load(root)
            for wanted,action in [('RESERVED','RECONCILE_DISPATCH'),('GENERATED','INSPECT_SOURCE')]:
                for jid,job in pending.data['jobs'].items():
                    if job['status']==wanted:
                        return {'action':action,'job_id':jid,'outputs':job['outputs'],'new_generation':False,'writes':False}

        result=sibling('layered').next_action(root,layered_spec,layered_output)
        return {**result,'action':result['status'],'workflow':'layered','writes':False}
    if not (root / 'queue.json').exists(): return {'action': 'INSPECT_INPUTS_THEN_PREPARE_ONE_JOB', 'writes': False}
    run = q.Run.load(root)
    if mode == 'review': return {'action': 'INSPECT_ONLY', 'jobs': run.data['jobs'], 'writes': False}
    for status, action in [('RESERVED', 'RECONCILE_DISPATCH'), ('GENERATED', 'INSPECT_SOURCE')]:
        for jid, job in run.data['jobs'].items():
            if job['status'] == status:
                return {'action': action, 'job_id': jid, 'outputs': job['outputs'], 'new_generation': False}
    completed=[]
    for jid, job in run.data['jobs'].items():
        if job['status'] == 'FAILED':
            return {'action': 'REPAIR_OR_CHANGE_STRATEGY' if job['attempts'] < 2 else 'STOP_CHANGE_STRATEGY',
                    'job_id': jid, 'reason': job['failure'], 'new_generation': False}
        if job['status'] == 'ACCEPTED' and run.specs()[jid].get('artifact_contract', {}).get('deliverable') == 'animation':
            current = current_build(run, jid)
            if current is not None:
                released = current_release(run, jid, current)
                if released is not None:
                    completed.append({'job_id':jid,'archive':released['archive']})
                    continue
                return {'action': 'REVIEW_DELIVERY' if current['technical_ok'] and current['temporal_ok'] else 'REPAIR_DERIVED_FRAMES', 'job_id': jid, 'preview': current['draft_path'] + '/preview.html', 'draft_zip': current['draft_zip']['path'], 'new_generation': False}
            return {'action': 'EXTRACT_REGISTER_PREVIEW', 'job_id': jid, 'outputs': job['outputs'], 'new_generation': False}
    planned = run.plan_next()
    if planned['ready']:
        jid=planned['ready'][0]
        return {'action': 'PREPARE_AND_REVIEW_SHOT' if run.specs()[jid]['kind']=='generate' else 'DERIVE_EXISTING_PIXELS', 'job_id':jid, 'new_generation':False}
    if planned['gate']=='COMPLETE' and completed:
        return {'action':'DELIVER_RELEASE', **completed[0], 'completed':completed,'new_generation':False}
    if planned['gate']=='COMPLETE':
        layers=[{'job_id':jid,'layer_role':run.specs()[jid]['artifact_contract']['layer_role'],
                 'outputs':job['outputs']}
                for jid,job in run.data['jobs'].items()
                if job['status']=='ACCEPTED' and
                run.specs()[jid].get('artifact_contract',{}).get('artifact_type')=='layer_source']
        if layers:
            return {'action':'REGISTER_ACCEPTED_LAYER_SOURCES','sources':layers,
                    'animation_complete':False,'new_generation':False,
                    'instruction':'Register reviewed layer pixels and update the active layered spec; compose its preview and ZIP. Source acceptance is not animation completion.'}
    return {'action': 'DELIVER_ACCEPTED_SOURCES' if planned['gate'] == 'COMPLETE' else planned['gate'], 'new_generation': False}


def work_root(run, job_id):
    return f"work/{job_id}/attempt-{run.data['jobs'][job_id]['attempts']}"


def build_history(run, job_id):
    return history_at(run, work_root(run, job_id))


def history_at(run, prefix):
    rel = prefix + '/builds.json'
    if not (run.root / rel).exists(): return []
    env = q.read_json(q.safe_path(run.root, rel))
    q.require(env.get('sha256') == digest(env.get('entries')), 'Build history checksum changed')
    q.require(isinstance(env['entries'], list), 'Invalid build history')
    for ref in env['entries']:
        q.require(q.file_ref(run.root, ref['path']) == ref, 'Historical build receipt drift')
    return env['entries']


def verify_build(run, job_id, ref):
    q.require(q.file_ref(run.root, ref['path']) == ref, 'Build receipt changed')
    b = q.read_json(q.safe_path(run.root, ref['path']))
    c, _ = contract(run, job_id)
    q.require(run.data['jobs'][job_id]['status'] == 'ACCEPTED', 'Build source no longer accepted')
    q.require(b['contract_sha256'] == digest(c) and b['source'] == run.data['jobs'][job_id]['outputs'][0], 'Build scope/source changed')
    for f in b['files']:
        q.require(q.file_ref(run.root, f['path']) == f, 'Build file drift: ' + f['path'])
    draft = q.safe_path(run.root, b['index']['path']).parent
    q.require(q.file_ref(run.root,b['index']['path']) == b['index'], 'Draft index changed')
    index = q.read_json(draft/'package-index.json')
    for f in index['files']:q.require(q.file_ref(draft,f['path']) == f, 'Indexed draft bytes changed')
    m = q.read_json(draft/'petmos.animation.json')
    q.require(m['character_id'] == c['character'] and [f['id'] for f in m['forms']] == [c['form']], 'Wrong exported character/form')
    q.require(len(m['states']) == 1, 'One current-shot state per build')
    state=m['states'][0]
    q.require(state['id']==c['state'] and state['geometry']==c['final_geometry'] and state['timing_ms']==c['timing_ms']
              and state['airborne_indices']==c['airborne_indices'] and state['loop']==c['loop'] and len(state['frames'])==c['poses'],'Export differs from current-shot contract')
    q.require(q.file_ref(run.root,b['draft_zip']['path'])==b['draft_zip'],'Draft archive changed')
    return b


def current_build(run, job_id):
    history = build_history(run,job_id)
    return verify_build(run,job_id,history[-1]) if history else None


def build(root, job_id, mapping_path, target='frames-v1'):
    run=q.Run.load(Path(root));c,_=contract(run,job_id);job=run.data['jobs'][job_id]
    q.require(job['status']=='ACCEPTED' and c['deliverable']=='animation','Accept and review the requested animation source first')
    mapping=q.read_json(q.safe_path(run.root,mapping_path));map_ref=q.file_ref(run.root,mapping_path)
    q.require(mapping.get('contract_sha256')==digest(c) and mapping.get('job_id')==job_id,'Map is not bound to this current shot')
    q.require(len(mapping.get('crops',[]))==c['poses'],'Crop count differs from ordered poses')
    history=build_history(run,job_id)
    if history:
        previous=verify_build(run,job_id,history[-1])
        if previous['map']==map_ref and previous['target']==target:return previous
    outrel=work_root(run,job_id)+f'/build-{len(history)+1:04d}'
    out=q.safe_path(run.root,outrel,must_exist=False)
    q.require(not out.exists(),'Incomplete build directory: inspect/quarantine before retrying; never overwrite')
    imp=sibling('importer');exporter=sibling('bundle')
    # Everything is local and bounded. Failed outputs remain inspection drafts, not accepted releases.
    result=imp.extract(run.root,job['outputs'][0],mapping,c['final_geometry'],outrel+'/frames')
    raw_frames = list(result['frames'])
    lock = c.get('pixel_lock')
    if lock:
        assets = {a['id']: a for a in run.data['plan']['assets']}
        base = q.safe_path(run.root,assets[lock['source_asset']]['path'])
        mask = q.safe_path(run.root,assets[lock['mask_asset']]['path'])
        locked=[];lock_reports=[]
        for i,raw in enumerate(raw_frames):
            rel=outrel+f'/locked/frame_{i+1:03d}.png'
            lock_reports.append(px.enforce_edit_zone(base,run.root/raw['path'],mask,run.root/rel))
            locked.append(q.file_ref(run.root,rel))
        result['unlocked_frames']=raw_frames;result['frames']=locked;result['pixel_lock_reports']=lock_reports
    paths=[f['path'] for f in result['frames']]
    temporal=imp.temporal_diagnostics([run.root/x for x in paths],c.get('holds_after',[]),loop=c['loop'])
    character={'schema_version':1,'character_id':c['character'],'display_name':c['character'],
        'forms':[{'id':c['form']}],'geometry':c['final_geometry'],'states':[{'id':c['state'],'form':c['form'],'frames':paths,
        'timing_ms':c['timing_ms'],'airborne_indices':c['airborne_indices'],'loop':c['loop']}],
        'behavior_notes':['Asset handoff only. No target application integration is claimed.']}
    new_json(run.root,outrel+'/import.json',result)
    new_json(run.root,outrel+'/temporal.json',temporal)
    new_json(run.root,outrel+'/character.json',character)
    draft_rel=outrel+'/draft';draft=run.root/draft_rel
    preview=exporter.make_preview(run.root,outrel+'/character.json',target,draft)
    exporter.write_json(draft/'scope.json',{'job_id':job_id,'contract_sha256':digest(c),'source':job['outputs'][0],
        'map':map_ref,'scope':'ONE_CURRENT_SHOT','semantic_review':'Source and motion review remain different steps.'})
    exporter.write_json(draft/'temporal-qa.json',temporal)
    # Rebuild the index once before any review; never amend an already reviewed preview.
    index={'schema':'petmos.package-index/1','status':'DRAFT','files':[q.file_ref(draft,f.relative_to(draft).as_posix()) for f in sorted(draft.rglob('*')) if f.is_file() and f.name!='package-index.json']}
    exporter.write_json(draft/'package-index.json',index)
    zip_rel=outrel+'/DRAFT-assets.zip'
    exporter.zip_new(run.root/zip_rel,[(f.relative_to(draft).as_posix(),f.read_bytes()) for f in sorted(draft.rglob('*')) if f.is_file()])
    files=[q.file_ref(run.root,outrel+'/'+n) for n in ('import.json','temporal.json','character.json')]+result['frames']+([f for f in raw_frames if f not in result['frames']])+[map_ref]
    receipt={'schema':'petmos.build/1','job_id':job_id,'contract_sha256':digest(c),'source':job['outputs'][0],
        'map':map_ref,'target':target,'files':files,'draft_path':draft_rel,'index':q.file_ref(run.root,draft_rel+'/package-index.json'),
        'draft_zip':q.file_ref(run.root,zip_rel),'technical_ok':preview['geometry_ok'],'temporal_ok':temporal['ok'],
        'visual_motion_review':'NOT_RUN','runtime_acceptance':'NOT_RUN'}
    receipt_ref=new_json(run.root,outrel+'/receipt.json',receipt)
    history.append(receipt_ref)
    q.atomic_json(q.safe_path(run.root,work_root(run,job_id)+'/builds.json',must_exist=False),{'entries':history,'sha256':digest(history)})
    return receipt


def current_release(run,job_id,b):
    path=work_root(run,job_id)+'/release.json'
    if not (run.root/path).exists():return None
    env=q.read_json(q.safe_path(run.root,path));record=env['data']
    q.require(env.get('sha256')==digest(record),'Release record drift')
    # A newer build legitimately makes an old approval stale, not reusable.
    if record['index']!=b['index']:return None
    for key in ('archive','approval'):
        q.require(q.file_ref(run.root,record[key]['path'])==record[key],'Released file or approval changed')
    return record


def release_build(root,job_id,approval_path,output):
    run=q.Run.load(Path(root));b=current_build(run,job_id)
    q.require(b is not None and b['technical_ok'] and b['temporal_ok'],'No technically eligible current build')
    previous=current_release(run,job_id,b)
    if previous is not None:return {'status':'APPROVED_LOCAL_ASSET_HANDOFF','path':str(run.root/previous['archive']['path']),'reused':True,'runtime_acceptance':'NOT_RUN'}
    approval=q.safe_path(run.root,approval_path)
    out=Path(output).resolve()
    q.require(out.is_relative_to(run.root),'Place release inside the run so checkpoint/resume can verify it')
    relative=out.relative_to(run.root).as_posix();q.safe_path(run.root,relative,must_exist=False)
    result=sibling('bundle').release(run.root/b['draft_path'],approval,out)
    record={'schema':'petmos.completed-release/1','index':b['index'],'archive':q.file_ref(run.root,relative),'approval':q.file_ref(run.root,approval_path)}
    rel=work_root(run,job_id)+'/release.json'
    if (run.root/rel).exists():
        old=q.file_ref(run.root,rel)
        record['previous_release']=new_json(run.root,work_root(run,job_id)+'/release-history-'+old['sha256'][:16]+'.json',q.read_json(run.root/rel))
    q.atomic_json(q.safe_path(run.root,rel,must_exist=False),{'data':record,'sha256':digest(record)})
    return result


def checkpoint_refs(run):
    wanted=set()
    attempts=set()
    for d in run.data['dispatches']:
        for item in d['jobs']:
            wanted.update(ref['path'] for ref in item.get('preflight',{}).values())
            for prior in item.get('prior_acceptances',[]):
                wanted.update(ref['path'] for ref in prior.values())
            attempts.add((item['job_id'],item['attempt']))
    for adoption in run.data.get('contract_adoptions',[]):wanted.add(adoption['previous_plan']['path'])
    for jid,attempt in sorted(attempts):
        prefix=f"work/{jid}/attempt-{attempt}"
        history=history_at(run,prefix)
        if not history:continue
        release_rel=prefix+'/release.json';seen=set()
        while (run.root/release_rel).exists():
            q.require(release_rel not in seen and len(seen)<512,'Invalid release-history chain')
            seen.add(release_rel)
            env=q.read_json(q.safe_path(run.root,release_rel));record=env['data']
            q.require(env['sha256']==digest(record),'Checkpoint release record drift')
            wanted.add(release_rel)
            for k in ('archive','approval'):
                q.require(q.file_ref(run.root,record[k]['path'])==record[k],'Checkpoint release file drift');wanted.add(record[k]['path'])
            previous=record.get('previous_release')
            if previous is None:break
            q.require(q.file_ref(run.root,previous['path'])==previous,'Historical release record changed')
            release_rel=previous['path']
        wanted.add(prefix+'/builds.json')
        for ref in history:
            wanted.add(ref['path']);b=q.read_json(q.safe_path(run.root,ref['path']))
            for f in b['files']+[b['index'],b['draft_zip']]:
                q.require(q.file_ref(run.root,f['path'])==f,'Checkpoint build file drift');wanted.add(f['path'])
            d=run.root/b['draft_path'];index=q.read_json(q.safe_path(run.root,b['index']['path']))
            for f in index['files']:
                q.require(q.file_ref(d,f['path'])==f,'Checkpoint indexed-file drift')
                wanted.add(b['draft_path']+'/'+f['path'])
    return wanted


def measure(root, job_id, regions_path, output_relative):
    run=q.Run.load(Path(root))
    regions=[] if regions_path is None else q.read_json(q.safe_path(run.root,regions_path))
    q.require(isinstance(regions,list),'Expected a list of empty-space rectangles')
    result=measure_source(run,job_id,regions)
    ref=new_json(run.root,output_relative,result)
    return {'ok':result['ok'],'report':ref,'scope':result['scope'],'semantic_review':'NOT_RUN'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest='op', required=True)
    a = s.add_parser('prepare'); a.add_argument('run', type=Path); a.add_argument('--id', required=True)
    a = s.add_parser('next'); a.add_argument('run', type=Path); a.add_argument('--mode', choices=['run', 'review', 'stop'], default='run'); a.add_argument('--layered-spec'); a.add_argument('--layered-output')
    a = s.add_parser('measure'); a.add_argument('run', type=Path); a.add_argument('--id', required=True); a.add_argument('--regions'); a.add_argument('--output', required=True)
    a = s.add_parser('adopt'); a.add_argument('run', type=Path); a.add_argument('--id', required=True); a.add_argument('--contract', required=True); a.add_argument('--evidence', required=True)
    a = s.add_parser('build'); a.add_argument('run', type=Path); a.add_argument('--id', required=True); a.add_argument('--map', required=True); a.add_argument('--target', choices=['frames-v1','ember-assets-v1'], default='frames-v1')
    a = s.add_parser('release'); a.add_argument('run', type=Path); a.add_argument('--id', required=True); a.add_argument('--approval', required=True); a.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    try:
        if a.op == 'prepare': out = prepare(a.run, a.id)
        elif a.op == 'measure': out = measure(a.run, a.id, a.regions, a.output)
        elif a.op == 'adopt': out = adopt_contract(a.run, a.id, a.contract, a.evidence)
        elif a.op == 'build': out = build(a.run, a.id, a.map, a.target)
        elif a.op == 'release': out = release_build(a.run, a.id, a.approval, a.output)
        else: out = next_action(a.run, a.mode, layered_spec=a.layered_spec, layered_output=a.layered_output)
        print(json.dumps(out, ensure_ascii=False, indent=2)); return 1 if out.get('ok') is False else 0
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(exc)})); return 2


if __name__ == '__main__':
    raise SystemExit(main())
