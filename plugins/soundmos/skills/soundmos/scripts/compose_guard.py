"""soundMOS optional local checks. Stdlib only; no network, audio or model calls.
A result checks supplied data, not native host behavior or musical quality.
"""
from __future__ import annotations
import json, sys, argparse, hashlib, re
from typing import Any

def issue(code: str, detail: str, severity: str = "REVIEW") -> dict:
    return {"code":code,"severity":severity,"detail":detail}

def _records(value: Any, name: str) -> list[dict]:
    if not isinstance(value,list) or any(not isinstance(x,dict) for x in value):
        raise ValueError(name+" must be a list of objects")
    return value

def _strings(value: Any, name: str) -> list[str]:
    if not isinstance(value,list) or any(not isinstance(x,str) for x in value):
        raise ValueError(name+" must be a list of strings")
    return value

def _esc(s: str) -> str:
    return s.replace("~","~0").replace("/","~1")

def diff_paths(a: Any, b: Any, path: str = "") -> list[str]:
    if type(a) is not type(b): return [path or "/"]
    if isinstance(a,dict):
        out=[]
        for k in sorted(set(a)|set(b)):
            p=path+"/"+_esc(str(k))
            out.extend([p] if k not in a or k not in b else diff_paths(a[k],b[k],p))
        return out
    if isinstance(a,list):
        if len(a)!=len(b): return [path or "/"]
        return [v for i,(x,y) in enumerate(zip(a,b)) for v in diff_paths(x,y,path+"/"+str(i))]
    return [] if a==b else [path or "/"]

def check_scope(before: dict, after: dict, allowed_paths: list[str]) -> list[dict]:
    if not isinstance(allowed_paths,list) or any(not isinstance(x,str) or not x.startswith("/") for x in allowed_paths):
        raise ValueError("allowed_paths must be JSON-pointer paths")
    if not isinstance(before,dict) or not isinstance(after,dict):raise ValueError("before/after must be objects")
    changed=diff_paths(before,after)
    bad=[p for p in changed if not any(p==a or p.startswith(a.rstrip("/")+"/") for a in allowed_paths)]
    return [issue("OUT_OF_SCOPE",p,"FAIL") for p in bad]

def validate_state(state: dict) -> list[dict]:
    out=[]
    if not isinstance(state,dict): raise ValueError("state must be an object")
    for k in ("song_id","working_version","language","task"):
        if not isinstance(state.get(k),str) or not state[k].strip():out.append(issue("STATE_MISSING",k,"FAIL"))
    for d in _records(state.get("decisions",[]),"decisions"):
        if d.get("status") not in {"PROPOSED","SELECTED","LOCKED","REJECTED","SUPERSEDED"}:
            out.append(issue("DECISION_STATUS",str(d.get("field")),"FAIL"))
        if d.get("status") in {"SELECTED","LOCKED"} and not d.get("source"):
            out.append(issue("APPROVAL_SOURCE_MISSING",str(d.get("field")),"FAIL"))
    return out

def repair_route(feedback: dict) -> dict:
    if not isinstance(feedback,dict):raise ValueError("feedback must be object")
    kind=feedback.get("kind")
    routes={"diction":"prosody","voice":"vocal_plan","flat_hook":"composition",
            "literal":"lyrics","cryptic":"lyrics","samey":"album_comparison"}
    layer=routes.get(kind,"clarify_material_gap")
    repeats=feedback.get("failed_repairs",0)
    if type(repeats) is not int or repeats<0:raise ValueError("failed_repairs must be nonnegative int")
    return {"layer":layer,"reset_diagnosis":repeats>=2,
            "composition_edit_allowed":not feedback.get("same_composition",False),
            "basis":"declared feedback classification; not automatic causal diagnosis"}

def _letters(s: str) -> str:
    return "".join(c.casefold() for c in s if c.isalnum())

def check_annotation(row: dict) -> dict:
    """Count supplied syllable segments, never guess a language's syllables."""
    if not isinstance(row,dict) or not isinstance(row.get("text"),str):
        raise ValueError("annotation needs text")
    parts=row.get("syllables")
    if parts is None:
        return {"status":"UNKNOWN","count":None,"issues":[issue("SEGMENTATION_MISSING","No supplied segmentation; no count invented.")],"pronunciation_verified":False}
    if not isinstance(parts,list) or not parts or any(not isinstance(p,str) or not _letters(p) for p in parts):
        raise ValueError("syllables must be non-empty text segments")
    out=[]
    if _letters("".join(parts))!=_letters(row['text']):
        out.append(issue("TEXT_SEGMENT_MISMATCH","Segments do not reconstruct normalized text.","FAIL"))
    if not isinstance(row.get("source"),str) or not row['source'].strip():
        out.append(issue("ANNOTATION_SOURCE_MISSING","Who supplied these segments?","FAIL"))
    n=len(parts)
    if 'declared_count' in row and type(row['declared_count']) is not int:raise ValueError('declared_count must be an integer')
    if row.get("declared_count",n)!=n:
        out.append(issue("COUNT_MISMATCH",f"Declared {row.get('declared_count')}; segments {n}.","FAIL"))
    stress=row.get("stresses")
    if stress is not None and (not isinstance(stress,list) or len(stress)!=n or any(type(v) is not int or v not in (0,1,2) for v in stress)):
        out.append(issue("STRESS_MAP_INVALID","Expected one 0/1/2 annotation per syllable.","FAIL"))
    return {"status":"FAIL" if any(i['severity']=='FAIL' for i in out) else "ANNOTATION_COUNT_CHECKED",
            "count":n,"issues":out,"pronunciation_verified":False,
            "basis":"count of supplied segments; source and linguistic correctness not independently verified"}

def check_alignment(source: dict, target: dict, mapping: dict | None) -> dict:
    sa,ta=check_annotation(source),check_annotation(target)
    if sa['status']=='FAIL' or ta['status']=='FAIL':
        return {"status":"FAIL","issues":sa['issues']+ta['issues'],"audio_verified":False}
    if sa['count'] is None or ta['count'] is None or mapping is None:
        return {"status":"MELODY_MATCH_UNVERIFIED","issues":[issue("MELODY_MAP_MISSING","Counts alone do not establish a melodic fit.")],"audio_verified":False}
    if not isinstance(mapping,dict):raise ValueError("mapping must be an object")
    notes=_records(mapping.get('notes',[]),'notes');assignment=mapping.get('target_note_syllables',[]);out=[]
    if not isinstance(assignment,list):raise ValueError('target_note_syllables must be a list')
    if any('accent' in n and type(n['accent']) is not bool for n in notes):raise ValueError('accent must be boolean')
    if target.get('stresses') is None:out.append(issue('STRESS_UNKNOWN','No target stress annotation supplied.'))
    if not mapping.get('source_ref'):out.append(issue('MELODY_SOURCE_MISSING','Notation/audio locator needed.','FAIL'))
    if not isinstance(notes,list) or not notes or len(notes)!=len(assignment):
        return {"status":"FAIL","issues":[issue('NOTE_MAP_INVALID','One target syllable index per note; null is allowed for rest.','FAIL')],"audio_verified":False}
    seen=[]
    for note,idx in zip(notes,assignment):
        if idx is None:continue
        if type(idx) is not int or not 0<=idx<ta['count']:
            out.append(issue('SYLLABLE_INDEX_INVALID',str(idx),'FAIL'));continue
        seen.append(idx)
        if note.get('accent',False) and (target.get('stresses') or [1]*ta['count'])[idx]==0:
            out.append(issue('WEAK_SYLLABLE_ON_ACCENT',str(idx)))
    if sorted(set(seen))!=list(range(ta['count'])):out.append(issue('UNCOVERED_SYLLABLE','All target syllables need an onset or stated treatment.','FAIL'))
    if any(b<a for a,b in zip(seen,seen[1:])):out.append(issue('SYLLABLE_ORDER','Syllable order reverses.','FAIL'))
    return {"status":"FAIL" if any(x['severity']=='FAIL' for x in out) else "ALIGNMENT_REVIEW" if out else "MAPPING_CONSISTENT",
            "issues":out,"audio_verified":False,"basis":"supplied notation map checked; no playback or source authenticity verified"}

def check_composition(before: dict, after: dict, same_melody: bool, selected_reference: str | None) -> list[dict]:
    if type(same_melody) is not bool:raise ValueError('same_melody must be boolean')
    if not isinstance(before,dict) or not isinstance(after,dict):raise ValueError('composition states must be objects')
    if not same_melody:return []
    out=[]
    if not selected_reference:out.append(issue('REFERENCE_UNRESOLVED','Exact same-melody reference is not selected.'))
    for key in ('section_order','phrase_slots','meter','tempo','vocal_roles'):
        if before.get(key)!=after.get(key):out.append(issue('COMPOSITION_DRIFT',key,'FAIL'))
    return out

def check_media(media: dict) -> list[dict]:
    if not isinstance(media,dict):raise ValueError('media must be an object')
    out=[];kinds={x.get('kind') for x in _records(media.get('evidence',[]),'evidence')}
    if media.get('claims_listened') and 'audio_listening_observation' not in kinds:
        out.append(issue('LISTENING_UNSUPPORTED','Metadata, audio bytes and measurement are not listening.','FAIL'))
    refs=_strings(media.get('references',[]),'references');selected=media.get('selected_reference')
    if selected and selected not in refs:out.append(issue('REFERENCE_NOT_IN_SET','Selected take absent from provided set.','FAIL'))
    if selected and not media.get('selection_source'):out.append(issue('SELECTION_SOURCE_MISSING','Link order is not owner selection.','FAIL'))
    if len(refs)>1 and not selected:out.append(issue('REFERENCE_UNRESOLVED','Several takes; no explicit selection.'))
    return out

def check_notation(cell: dict) -> list[dict]:
    from fractions import Fraction
    if not isinstance(cell,dict):raise ValueError('cell must be an object')
    beats=cell.get('beats_per_bar');bars=cell.get('bars');out=[]
    if type(beats) is not int or beats<=0 or type(bars) is not int or bars<=0:
        raise ValueError('positive integer beats_per_bar and bars required')
    cursor=Fraction(0)
    for e in _records(cell.get('events',[]),'events'):
        if 'start' not in e or 'duration' not in e:raise ValueError('event needs start/duration')
        start=Fraction(str(e['start']));dur=Fraction(str(e['duration']));pitch=e.get('pitch')
        if dur<=0 or start!=cursor:out.append(issue('EVENT_TIMING','Use consecutive positive events and explicit rests.','FAIL'))
        if pitch is not None and (type(pitch) is not int or not 0<=pitch<=127):out.append(issue('PITCH_RANGE','MIDI pitch must be 0..127 or null.','FAIL'))
        cursor=start+dur
    if cursor!=beats*bars:out.append(issue('BAR_TOTAL',f'Events end at {cursor}; expected {beats*bars}.','FAIL'))
    if not cell.get('basis'):out.append(issue('NOTATION_BASIS','Identify source or proposed synthetic notation.','FAIL'))
    return out

def check_semantic_evidence(text: str, required_units: list[str], units: dict) -> list[dict]:
    if not isinstance(text,str) or not isinstance(units,dict) or not isinstance(required_units,list):
        raise ValueError('text, required_units list and units object required')
    out=[]
    _strings(required_units,'required_units')
    for key in required_units:
        item=units.get(key)
        if not isinstance(item,dict):out.append(issue('SEMANTIC_UNIT_MISSING',key,'FAIL'));continue
        anchor=item.get('anchor')
        if not isinstance(anchor,str) or not anchor or anchor not in text:
            out.append(issue('SEMANTIC_ANCHOR_MISSING',key,'FAIL'))
        if not item.get('reviewer_basis'):
            out.append(issue('SEMANTIC_REVIEW_BASIS_MISSING',key))
    return out

def check_vocals(plan: dict) -> list[dict]:
    if not isinstance(plan,dict):raise ValueError('vocal plan must be object')
    excluded=set(_strings(plan.get('excludes',[]),'excludes'));out=[]
    for sec in _records(plan.get('sections',[]),'sections'):
        roles=_records(sec.get('roles',[]),'roles');name=sec.get('id','unknown')
        for role in roles:
            if role.get('role')=='harmony' and ('backing_vocals' in excluded or 'all_harmonies' in excluded):
                out.append(issue('HARMONY_EXCLUDED',name,'FAIL'))
            if role.get('role')=='harmony' and role.get('voice')=='male' and 'male_backing_vocals' in excluded:
                out.append(issue('MALE_HARMONY_EXCLUDED',name,'FAIL'))
            if sec.get('must_be_sung') and role.get('delivery') in {'spoken','nearly_spoken','whispered'}:
                out.append(issue('SUNG_DELIVERY_CONFLICT',name,'FAIL'))
        if len(roles)>1 and sec.get('solo_only'):out.append(issue('SOLO_ROLE_CONFLICT',name,'FAIL'))
    if plan.get('mic')=='distorted' and 'mic_distortion' in excluded:
        out.append(issue('MIC_PROCESSING_CONFLICT','Performed rasp does not require mic distortion.','FAIL'))
    return out

SUNO_CAPS = {'style': 1000, 'lyrics': 5000}
_UNSET = object()

def _suno_limit(value: Any, name: str) -> int:
    cap=SUNO_CAPS[name]
    if value is _UNSET:return cap
    if type(value) is not int or not 1<=value<=cap:
        raise ValueError(f'{name} budget must be an integer from 1 to {cap}; omit it for the fixed cap')
    return value

def compile_paste(lyrics: Any = _UNSET, style: Any = _UNSET, exclude: Any = _UNSET,
                  budget: Any = _UNSET, required_hook: str | None = None,
                  vocal_plan: dict | None = None, *, lyrics_budget: Any = _UNSET,
                  instrumental: bool = False, prior_receipt: dict | None = None) -> dict:
    """Check exact final Suno fields; never expand, normalize, shorten or save them.

    The existing budget argument is STYLE-only. Both owner caps always apply;
    explicit budgets may only tighten them. Omission differs from JSON null.
    A receipt binds this local check's inputs, not host delivery or authenticity.
    """
    limits={'style':_suno_limit(budget,'style'),
            'lyrics':_suno_limit(lyrics_budget,'lyrics')}
    if type(instrumental) is not bool:raise ValueError('instrumental must be a boolean')
    fields={k:v for k,v in (('lyrics',lyrics),('style',style),('exclude',exclude)) if v is not _UNSET}
    if not any(k in fields for k in SUNO_CAPS):raise ValueError('supply lyrics, style or both')
    if any(not isinstance(v,str) for v in fields.values()):raise ValueError('paste fields must be strings')
    if required_hook is not None and not isinstance(required_hook,str):raise ValueError('required_hook must be a string or null')
    if required_hook and 'lyrics' not in fields:raise ValueError('required_hook requires supplied lyrics')
    if prior_receipt is not None and not isinstance(prior_receipt,dict):raise ValueError('prior_receipt must be an object')
    out=[];checks={};counts={}
    for name,value in fields.items():
        raw=value.encode('utf-8',errors='strict')
        if name not in SUNO_CAPS:continue
        points=len(value);units=len(value.encode('utf-16-le',errors='strict'))//2
        limit=limits[name]
        within=points<=limit and units<=limit
        content=bool(value.strip()) or (name=='lyrics' and instrumental)
        checks[name]={'codepoints':points,'utf16_units':units,'utf8_bytes':len(raw),
                      'limit':limit,'within_budget':within,'content_allowed':content,
                      'sha256_utf8':hashlib.sha256(raw).hexdigest()}
        counts.update({name+'_codepoints':points,name+'_utf16_units':units,name+'_utf8_bytes':len(raw)})
        if not within:out.append(issue(name.upper()+'_BUDGET',f'{points} Unicode code points / {units} UTF-16 units; cap {limit}.','FAIL'))
        if not content:out.append(issue(name.upper()+'_EMPTY','Empty or whitespace-only field; empty lyrics require instrumental=true.','FAIL'))
    if required_hook and required_hook not in lyrics:out.append(issue('HOOK_CHANGED','Selected exact hook absent.','FAIL'))
    if vocal_plan is not None:out.extend(check_vocals(vocal_plan))
    context={'fields':fields,'limits':{k:limits[k] for k in checks},
             'instrumental':instrumental,'required_hook':required_hook,'vocal_plan':vocal_plan}
    wire=json.dumps(context,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    receipt={'contract':'soundmos-suno-paste-v1',
             'sha256_utf8':hashlib.sha256(wire.encode('utf-8',errors='strict')).hexdigest()}
    matches=None if prior_receipt is None else prior_receipt==receipt
    if matches is False:out.append(issue('STALE_PASTE_RECEIPT','Final fields or checked constraints changed; use the new check, not the earlier receipt.','FAIL'))
    return {**fields,**counts,'field_checks':checks,'receipt':receipt,'prior_receipt_matches':matches,
            'normalization':'none','issues':out,
            'status':'FAIL' if any(i['severity']=='FAIL' for i in out) else 'PASTE_STRUCTURE_CHECKED',
            'platform_adherence_verified':False,'native_host_verified':False,'audio_qa_verified':False,
            'scope':'Exact supplied Suno fields and declared hook/vocal checks; no platform, native-host or audio acceptance.'}

def check_claim(claim: str, evidence: dict) -> list[dict]:
    if not isinstance(claim,str) or not isinstance(evidence,dict):raise ValueError('claim string and evidence object required')
    requirements={
      'TEXT_REVIEWED':['text_ref','text_review'],
      'MELODY_MATCH_REVIEWED':['melody_ref','onset_review','stress_review','held_note_review'],
      'AUDIO_QA_REVIEWED':['take_ref','listening_observation','scope'],
      'SAVED':['authorization_ref','write_receipt','exact_readback','target_scope'],
      'BEST_OF_TESTED':['compared_refs','criterion','comparison_observations']}
    if claim=='FULLY_OPTIMIZED':return [issue('UNBOUNDED_OPTIMUM','Use a bounded tested criterion, not a global optimum.','FAIL')]
    if claim not in requirements:return [issue('CLAIM_UNKNOWN',claim)]
    absent=[k for k in requirements[claim] if not evidence.get(k)]
    return [issue('CLAIM_EVIDENCE_MISSING',f'{claim}: '+', '.join(absent),'FAIL')] if absent else []

def compare_motifs(current: list[dict], corpus: list[dict], expected_count: int | None = None) -> dict:
    _records(current,'current motifs');_records(corpus,'corpus motifs')
    if expected_count is not None and (type(expected_count) is not int or expected_count<0):raise ValueError('expected_count must be a nonnegative integer or null')
    if any(not x.get('motif') or not x.get('function') for x in current+corpus):raise ValueError('motif and function are required')
    findings=[]
    for a in current:
        for b in corpus:
            if a.get('motif')==b.get('motif') and a.get('function')==b.get('function'):
                if not a.get('intentional_recurrence',False):
                    findings.append(issue('MOTIF_FUNCTION_OVERLAP',f"{a.get('motif')}: {b.get('source','source unspecified')}"))
    sources={x.get('source') for x in corpus if x.get('source')}
    coverage='UNKNOWN' if expected_count is None else 'COMPLETE_DECLARED_SET' if len(sources)==expected_count else 'PARTIAL'
    return {'coverage':coverage,'reviewed_sources':len(sources),'issues':findings,
            'basis':'manually coded motifs/functions, not automatic semantic or cliché detection'}

def source_route(claim: dict) -> dict:
    if not isinstance(claim,dict):raise ValueError('claim must be object')
    if claim.get('conflict'):return {'route':'RESOLVE_OR_REPORT_CONFLICT','current_verified':False}
    if claim.get('changing') and claim.get('decision_critical'):
        return {'route':'VERIFY_PRIMARY','current_verified':False}
    return {'route':'REUSE_RELEVANT_CRAFT_OR_SOURCE','current_verified':False}

def _load_json(path: str) -> dict:
    from pathlib import Path
    p=Path(path)
    if p.stat().st_size>1024*1024:raise ValueError('input exceeds 1 MiB')
    def unique(pairs):
        out={}
        for k,v in pairs:
            if k in out:raise ValueError('duplicate JSON key: '+k)
            out[k]=v
        return out
    def invalid_constant(x):raise ValueError('Nonfinite JSON number: '+x)
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=invalid_constant)

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation',choices=['state','scope','annotation','alignment','composition','media','notation','semantics','vocals','paste','claim','motifs','source'])
    p.add_argument('input');a=p.parse_args()
    try:
        v=_load_json(a.input)
        funcs={'state':lambda:validate_state(v),'scope':lambda:check_scope(**v),
               'annotation':lambda:check_annotation(v),'alignment':lambda:check_alignment(**v),
               'composition':lambda:check_composition(**v),'media':lambda:check_media(v),
               'notation':lambda:check_notation(v),'semantics':lambda:check_semantic_evidence(**v),
               'vocals':lambda:check_vocals(v),'paste':lambda:compile_paste(**v),
               'claim':lambda:check_claim(**v),'motifs':lambda:compare_motifs(**v),'source':lambda:source_route(v)}
        result=funcs[a.operation]();print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
        issues=result if isinstance(result,list) else result.get('issues',[])
        return 1 if any(i.get('severity')=='FAIL' for i in issues) else 0
    except (ValueError,TypeError,KeyError,OSError,UnicodeError) as exc:
        print(json.dumps({'status':'INPUT_ERROR','detail':str(exc)},ensure_ascii=False));return 2

if __name__=='__main__':
    raise SystemExit(main())
