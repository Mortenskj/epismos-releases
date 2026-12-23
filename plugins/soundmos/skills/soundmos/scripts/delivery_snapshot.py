"""Exact, local song-card snapshot; no storage, network, UI or audio claims."""
import json,sys,hashlib
from compose_guard import compile_paste, _load_json

def build(data, previous=None, expected_revision=None):
    if not isinstance(data,dict): raise ValueError('data must be an object')
    allowed={'song_id','title','language','fields','settings','protected_spans','instrumental','budget','lyrics_budget'}
    if set(data)-allowed: raise ValueError('unknown snapshot fields')
    for k in ('song_id','title','language'):
        if not isinstance(data.get(k),str) or not data[k].strip():raise ValueError(k+' must be nonempty text')
    fields=data.get('fields')
    if not isinstance(fields,dict) or set(fields)-{'style','lyrics','exclude'}:raise ValueError('invalid fields')
    settings=data.get('settings',{})
    if not isinstance(settings,dict):raise ValueError('settings must be object; unset is omitted')
    # Serialization rejects NaN, Infinity and invalid Unicode; preserve text exactly.
    json.dumps(settings,allow_nan=False,ensure_ascii=False).encode('utf-8')
    spans=data.get('protected_spans',[])
    if not isinstance(spans,list) or any(not isinstance(s,str) or not s for s in spans):raise ValueError('protected_spans must contain nonempty strings')
    revision=1;issues=[]
    if previous is not None:
        if not isinstance(previous,dict) or previous.get('song_id')!=data['song_id']:raise ValueError('song identity conflict')
        if previous.get('language')!=data['language']:raise ValueError('language conflict; start a separate language master')
        if type(previous.get('revision')) is not int or previous['revision']<1:raise ValueError('previous revision must be a positive integer')
        if type(expected_revision) is not int or expected_revision!=previous.get('revision'):raise ValueError('stale revision')
        # This failed draft no longer contains the original protected occurrence count.
        validation = previous.get('validation')
        prior_issues = validation.get('issues') if isinstance(validation, dict) else None
        if isinstance(prior_issues, list) and any(
            isinstance(item, dict) and item.get('code') == 'PROTECTED_OCCURRENCE_REMOVED'
            for item in prior_issues
        ):
            raise ValueError('previous draft lost protected lyrics; retry from the original checked base')
        revision=expected_revision+1
        fields={**previous.get('fields',{}),**fields}
        if 'settings' not in data:settings=dict(previous.get('settings',{}))
        data={**{k:v for k,v in previous.items() if k in allowed},**data}
        spans=list(dict.fromkeys(previous.get('protected_spans',[])+spans))
        if 'lyrics' in fields:
            for span in previous.get('protected_spans',[]):
                if fields['lyrics'].count(span)<previous.get('fields',{}).get('lyrics','').count(span):
                    issues.append({'code':'PROTECTED_OCCURRENCE_REMOVED','severity':'FAIL','detail':span})
    elif expected_revision is not None:raise ValueError('previous snapshot required')
    args={**fields,'instrumental':data.get('instrumental',False)}
    for k in ('budget','lyrics_budget'):
        if k in data:args[k]=data[k]
    validation=compile_paste(**args)
    for span in spans:
        if 'lyrics' in fields and span not in fields['lyrics']:
            issues.append({'code':'PROTECTED_SPAN_MISSING','severity':'FAIL','detail':span})
    issues=validation['issues']+issues
    # Exactly one aggregate status drives the header and every ready/export control.
    status='FAIL' if any(x['severity']=='FAIL' for x in issues) else 'TEXT_FIELDS_CHECKED'
    snapshot={**data,'revision':revision,'parent_revision':None if previous is None else expected_revision,
              'protected_spans':spans,'fields':dict(fields),'settings':dict(settings),
              'validation':{'status':status,'field_checks':validation['field_checks'],'issues':issues,
                            'budget_basis':'owner caps; exact codepoints and UTF-16','audio_qa':'UNVERIFIED'},
              'ready_for_copy':status=='TEXT_FIELDS_CHECKED'}
    wire=json.dumps(snapshot,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
    snapshot['snapshot_sha256']=hashlib.sha256(wire).hexdigest()
    return snapshot

if __name__=='__main__':
    try:
        request=_load_json(sys.argv[1]);result=build(**request)
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False));sys.exit(0 if result['ready_for_copy'] else 1)
    except (ValueError,TypeError,KeyError,OSError,UnicodeError) as e:
        print(json.dumps({'status':'INPUT_ERROR','detail':str(e)}));sys.exit(2)
