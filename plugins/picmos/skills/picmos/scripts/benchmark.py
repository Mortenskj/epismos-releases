"""Optional maintenance-only pairing of real PNG outputs. No image generation or judging."""
from __future__ import annotations
import hashlib,json,random
from preserve import read_png


def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def build_pairs(cases, *, seed=0):
    """Return reviewer cards and separate operator key. File names never become labels."""
    if not isinstance(cases,list) or not 0<len(cases)<=1000:raise ValueError('NONEMPTY_CASES_REQUIRED')
    if type(seed) is not int:raise ValueError('INTEGER_SEED_REQUIRED')
    rng=random.Random(seed);swaps=[i%2 for i in range(len(cases))];rng.shuffle(swaps)
    seen=set();cards=[];keys=[]
    for i,(case,swap) in enumerate(zip(cases,swaps),1):
        if not isinstance(case,dict):raise ValueError('CASE_OBJECT_REQUIRED')
        if set(case)-{'id','brief','A','B','source','criteria'}:raise ValueError('UNKNOWN_CASE_FIELD')
        if not isinstance(case.get('id'),str) or not case['id'].strip() or case['id'] in seen:raise ValueError('UNIQUE_CASE_ID_REQUIRED')
        seen.add(case['id'])
        if not isinstance(case.get('brief'),str) or not case['brief'].strip():raise ValueError('BRIEF_REQUIRED')
        criteria=case.get('criteria')
        if not isinstance(criteria,list) or not criteria or any(not isinstance(x,str) or not x.strip() for x in criteria) or len(set(criteria))!=len(criteria):raise ValueError('UNIQUE_CRITERIA_REQUIRED')
        images={}
        for arm in ('A','B'):
            if not isinstance(case.get(arm),str) or not case[arm]:raise ValueError('IMAGE_PATH_REQUIRED')
            im,h=read_png(case[arm]);images[arm]={'path':case[arm],'sha256':h,'dimensions':list(im.size)}
        source=None
        if case.get('source') is not None:
            if not isinstance(case['source'],str):raise ValueError('SOURCE_PATH_REQUIRED')
            im,h=read_png(case['source']);source={'path':case['source'],'sha256':h,'dimensions':list(im.size)}
        left,right=('B','A') if swap else ('A','B');pid=f'P{i:04d}'
        cards.append({'pair_id':pid,'brief':case['brief'],'criteria':list(criteria),
                      'left':pid+'/left.png','right':pid+'/right.png','source':pid+'/source.png' if source else None})
        keys.append({'pair_id':pid,'case_id':case['id'],'left_arm':left,'right_arm':right,'images':images,'source':source,
                     'identical_file_bytes':images['A']['sha256']==images['B']['sha256']})
    payload={'reviewer_cards':cards,'operator_key':keys,'seed':seed,'native_execution':'NOT_ATTESTED',
             'visual_review':'NOT_RUN','blinding':'LABELS_ONLY; image content or metadata can reveal the condition'}
    packet={**payload,'binding_sha256':digest(payload)}
    verify_packet(packet)
    return packet


def verify_packet(packet):
    """Structural validation plus checksum; no authentication against a rewriting actor."""
    import re
    required={'reviewer_cards','operator_key','seed','native_execution','visual_review','blinding','binding_sha256'}
    def require(ok, message):
        if not ok:raise ValueError(message)
    def text(x):return isinstance(x,str) and bool(x.strip())
    def image(ref):
        require(isinstance(ref,dict) and set(ref)=={'path','sha256','dimensions'},'IMAGE_REFERENCE_FIELDS')
        require(text(ref['path']),'IMAGE_REFERENCE_PATH')
        require(isinstance(ref['sha256'],str) and bool(re.fullmatch('[0-9a-f]{64}',ref['sha256'])),'IMAGE_REFERENCE_HASH')
        d=ref['dimensions'];require(isinstance(d,list) and len(d)==2 and all(type(v) is int and v>0 for v in d),'IMAGE_REFERENCE_DIMENSIONS')
    require(isinstance(packet,dict) and set(packet)==required,'PACKET_FIELDS_REQUIRED')
    require(type(packet['seed']) is int,'INTEGER_SEED_REQUIRED')
    require(packet['native_execution']=='NOT_ATTESTED' and packet['visual_review']=='NOT_RUN','PAIRING_CANNOT_ATTEST_EXECUTION_OR_REVIEW')
    require(text(packet['blinding']),'BLINDING_LIMIT_REQUIRED')
    cards=packet['reviewer_cards'];keys=packet['operator_key']
    require(isinstance(cards,list) and 0<len(cards)<=1000,'NONEMPTY_BOUNDED_CARDS_REQUIRED')
    require(isinstance(keys,list) and len(keys)==len(cards),'MATCHING_KEY_REQUIRED')
    case_ids=set()
    for i,(card,key) in enumerate(zip(cards,keys),1):
        pid=f'P{i:04d}'
        require(isinstance(card,dict) and set(card)=={'pair_id','brief','criteria','left','right','source'},'CARD_FIELDS_REQUIRED')
        require(isinstance(key,dict) and set(key)=={'pair_id','case_id','left_arm','right_arm','images','source','identical_file_bytes'},'KEY_FIELDS_REQUIRED')
        require(card['pair_id']==key['pair_id']==pid,'PAIR_ID_BINDING')
        require(text(key['case_id']) and key['case_id'] not in case_ids,'UNIQUE_CASE_ID_REQUIRED');case_ids.add(key['case_id'])
        require(text(card['brief']),'BRIEF_REQUIRED');criteria=card['criteria']
        require(isinstance(criteria,list) and bool(criteria) and all(text(v) for v in criteria),'CRITERIA_REQUIRED')
        require(len(set(criteria))==len(criteria),'UNIQUE_CRITERIA_REQUIRED')
        require(isinstance(key['left_arm'],str) and isinstance(key['right_arm'],str) and {key['left_arm'],key['right_arm']}=={'A','B'},'ARM_MAPPING_REQUIRED')
        require(isinstance(key['images'],dict) and set(key['images'])=={'A','B'},'TWO_IMAGES_REQUIRED')
        for ref in key['images'].values():image(ref)
        if key['source'] is not None:image(key['source'])
        require(card['left']==pid+'/left.png' and card['right']==pid+'/right.png','NEUTRAL_PATH_BINDING')
        require(card['source']==(pid+'/source.png' if key['source'] is not None else None),'SOURCE_PATH_BINDING')
        require(type(key['identical_file_bytes']) is bool and key['identical_file_bytes']==(key['images']['A']['sha256']==key['images']['B']['sha256']),'IDENTICAL_FLAG_BINDING')
    payload={k:v for k,v in packet.items() if k!='binding_sha256'}
    require(digest(payload)==packet['binding_sha256'],'PACKET_CHANGED')
    return True

MAX_EXPORT_BYTES=128*1024*1024  # local helper limit, not a model limit


def export_pairs(packet, reviewer_dir, operator_key_path, *, authorized=False):
    """Copy authorized PNG bytes under neutral names; no publication or metadata stripping."""
    from pathlib import Path
    import os
    if authorized is not True:raise ValueError('EXPLICIT_EXPORT_AUTHORIZATION_REQUIRED')
    verify_packet(packet)
    out=Path(reviewer_dir);key=Path(operator_key_path)
    if out.exists() or out.is_symlink() or key.exists() or key.is_symlink():raise FileExistsError('NEW_DESTINATIONS_REQUIRED')
    if key.resolve().is_relative_to(out.resolve()):raise ValueError('KEY_MUST_BE_OUTSIDE_REVIEWER_DIRECTORY')
    if not out.parent.is_dir() or not key.parent.is_dir():raise ValueError('EXISTING_PARENT_REQUIRED')
    files={};total=0
    for item in packet['operator_key']:
        pid=item['pair_id']
        if not isinstance(pid,str) or not __import__('re').fullmatch('P[0-9]{4,}',pid):raise ValueError('INVALID_PAIR_ID')
        mappings={'left':item['images'][item['left_arm']],'right':item['images'][item['right_arm']]}
        if item['source'] is not None:mappings['source']=item['source']
        for name,ref in mappings.items():
            path=Path(ref['path']);_,h=read_png(path)
            if h!=ref['sha256']:raise ValueError('STALE_PAIR_SOURCE')
            with path.open('rb') as f:raw=f.read(25*1024*1024+1)
            if hashlib.sha256(raw).hexdigest()!=h:raise ValueError('PAIR_SOURCE_CHANGED_DURING_READ')
            total+=len(raw)
            if total>MAX_EXPORT_BYTES:raise ValueError('EXPORT_SIZE_LIMIT')
            files[pid+'/'+name+'.png']=raw
    out.mkdir(mode=0o700)
    for relative,data in files.items():
        dst=out/relative;dst.parent.mkdir(exist_ok=True)
        with dst.open('xb') as f:f.write(data)
        if dst.read_bytes()!=data:raise RuntimeError('PAIR_READBACK_FAILED')
    with (out/'review.json').open('x',encoding='utf-8') as f:
        json.dump({'cards':packet['reviewer_cards'],'choices':['LEFT','RIGHT','TIE','ABSTAIN'],
                   'status':'AWAITING_ACTUAL_REVIEW','blinding_limit':packet['blinding']},f,ensure_ascii=False,indent=2)
    fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(packet,f,ensure_ascii=False,indent=2)
    reread=json.loads(key.read_text());verify_packet(reread)
    if reread!=packet:raise RuntimeError('KEY_READBACK_FAILED')
    return {'export':'WRITTEN_AND_READ_BACK','copied_images':len(files),'copied_bytes':total,
            'reviewer_directory':str(out),'operator_key':str(key),'visual_review':'NOT_RUN',
            'native_execution':'NOT_ATTESTED','privacy':'Original image metadata preserved; review sharing is a separate authorized action.'}


def summarize_votes(packet, votes, reviewers):
    """Count declared submitted judgements only. No statistical superiority or authenticity."""
    verify_packet(packet)
    if not isinstance(votes,list):raise ValueError('VOTE_LIST_REQUIRED')
    if not isinstance(reviewers,list) or not reviewers:raise ValueError('REVIEWERS_REQUIRED')
    registry={}
    for reviewer in reviewers:
        if not isinstance(reviewer,dict) or set(reviewer)!={'id','kind'}:raise ValueError('REVIEWER_FIELDS_REQUIRED')
        rid=reviewer['id'];kind=reviewer['kind']
        if not isinstance(rid,str) or not rid.strip() or rid in registry:raise ValueError('UNIQUE_REVIEWER_ID_REQUIRED')
        if kind not in ('human','model','operator'):raise ValueError('INVALID_REVIEWER_KIND')
        registry[rid]=kind
    cards={c['pair_id']:c for c in packet['reviewer_cards']};key={k['pair_id']:k for k in packet['operator_key']}
    expected={(pid,criterion,rid) for pid,c in cards.items() for criterion in c['criteria'] for rid in registry}
    seen=set();counts={};rows=[]
    for vote in votes:
        if not isinstance(vote,dict) or set(vote)-{'pair_id','criterion','reviewer_id','choice','comment'}:raise ValueError('INVALID_VOTE')
        fields=[vote.get(k) for k in ('pair_id','criterion','reviewer_id','choice')]
        if any(not isinstance(x,str) for x in fields):raise ValueError('VOTE_STRINGS_REQUIRED')
        pid,criterion,rid,choice=fields;identity=(pid,criterion,rid)
        if identity not in expected:raise ValueError('UNREQUESTED_VOTE')
        if identity in seen:raise ValueError('DUPLICATE_VOTE')
        if choice not in ('LEFT','RIGHT','TIE','ABSTAIN'):raise ValueError('INVALID_CHOICE')
        if 'comment' in vote and not isinstance(vote['comment'],str):raise ValueError('COMMENT_STRING_REQUIRED')
        seen.add(identity);kind=registry[rid]
        outcome=key[pid]['left_arm'] if choice=='LEFT' else key[pid]['right_arm'] if choice=='RIGHT' else choice
        bucket=counts.setdefault(kind,{}).setdefault(criterion,{'A':0,'B':0,'TIE':0,'ABSTAIN':0});bucket[outcome]+=1
        rows.append({'case_id':key[pid]['case_id'],'criterion':criterion,'reviewer_id':rid,'reviewer_kind':kind,'outcome':outcome})
    return {'status':'NOT_RUN' if not votes else 'COMPLETE_DECLARATIONS' if seen==expected else 'PARTIAL_DECLARATIONS',
            'expected_votes':len(expected),'recorded_votes':len(seen),'missing_votes':len(expected-seen),
            'per_kind_and_criterion':counts,'rows':rows,'global_quality_score':None,
            'evidence_authenticity':'CALLER_MUST_VERIFY','statistical_superiority':'NOT_INFERRED',
            'native_execution':'NOT_ATTESTED','note':'Repeated ratings are not independent cases. Human/model/operator declarations remain separate.'}
