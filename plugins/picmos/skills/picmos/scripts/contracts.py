"""Validate declared image work orders. No model calls and no semantic image judgment.

This module checks structured declarations, not natural-language intent or actual tool
availability. The caller must resolve source IDs against real, inspected host images.
"""
from __future__ import annotations
import json
from typing import Any, Iterable

OPERATIONS = {'CREATE','EDIT','REVIEW','PROMPT_ONLY','DELIVER'}

def source_registry(values) -> tuple[str,...]:
    if values is None or isinstance(values,(str,bytes,dict)):raise ValueError('SOURCE_REGISTRY_SEQUENCE_REQUIRED')
    try:items=tuple(values)
    except TypeError as e:raise ValueError('SOURCE_REGISTRY_SEQUENCE_REQUIRED') from e
    if any(not isinstance(x,str) or not x.strip() for x in items):raise ValueError('SOURCE_REGISTRY_IDS_REQUIRED')
    return items

def work_order_report(order: dict[str, Any], available_sources: Iterable[str] = ()) -> dict[str, Any]:
    errors: list[str] = []; warnings: list[str] = []
    if not isinstance(order,dict): return {'status':'FAIL','errors':['ORDER_NOT_OBJECT'],'warnings':[],'route':None}
    op=order.get('operation'); known=set(source_registry(available_sources))
    if not isinstance(op,str) or op not in OPERATIONS: errors.append('INVALID_OPERATION')
    intent=order.get('intent')
    if not isinstance(intent,str) or not intent.strip():errors.append('MISSING_INTENT')
    count=order.get('count',1)
    if type(count) is not int or count<1: errors.append('INVALID_COUNT')
    source=order.get('source_id')
    if op=='EDIT' and (not isinstance(source,str) or source not in known):errors.append('EDIT_SOURCE_UNRESOLVED')
    locks=order.get('protected',[])
    if not isinstance(locks,list) or any(not isinstance(x,str) or not x.strip() for x in locks):errors.append('INVALID_PROTECTED_FIELDS')
    mutable=order.get('mutable',[])
    if not isinstance(mutable,list) or any(not isinstance(x,str) or not x.strip() for x in mutable):errors.append('INVALID_MUTABLE_FIELDS')
    if isinstance(locks,list) and isinstance(mutable,list) and all(isinstance(x,str) for x in locks+mutable):
        if set(locks)&set(mutable):errors.append('PROTECTED_MUTABLE_CONFLICT')
    exact=order.get('exact_text',[])
    if not isinstance(exact,list) or any(not isinstance(x,str) for x in exact):errors.append('INVALID_EXACT_TEXT')
    policy=order.get('text_policy')
    if policy is not None and policy not in ['none','no_new','exact','preserve_source']:errors.append('INVALID_TEXT_POLICY')
    if policy=='none' and exact:errors.append('TEXT_POLICY_COPY_CONFLICT')
    if order.get('no_text') is True and policy not in [None,'none']:errors.append('CONFLICTING_TEXT_POLICIES')
    if policy=='exact' and not exact:errors.append('EXACT_COPY_REQUIRED')
    for field in ['avoid']:
        values=order.get(field,[])
        if not isinstance(values,list) or any(not isinstance(x,str) or not x.strip() for x in values):errors.append('INVALID_'+field.upper())
    if 'scene' in order:
        from scene import validate_scene
        try:validate_scene(order['scene'])
        except ValueError as exc:errors.append(str(exc))
    thesis=order.get('visual_thesis')
    if thesis is not None and (not isinstance(thesis,str) or not thesis.strip()):errors.append('INVALID_VISUAL_THESIS')
    size=order.get('dimensions')
    if size is not None and (not isinstance(size,list) or len(size)!=2 or any(type(v) is not int or v<1 for v in size)):errors.append('INVALID_DIMENSIONS')
    for flag in ('pixel_exact','no_text'):
        if flag in order and type(order[flag]) is not bool:errors.append('INVALID_BOOLEAN:'+flag)
    if order.get('no_text') is True and exact:errors.append('NO_TEXT_COPY_CONFLICT')
    try:resolve_references(order,known)
    except ValueError as exc:errors.append(str(exc))
    if op=='EDIT' and not mutable: warnings.append('EDIT_SCOPE_NEEDS_DESCRIPTION')
    routes={'CREATE':'NATIVE_CREATE','EDIT':'NATIVE_EDIT','REVIEW':'REVIEW_ONLY','PROMPT_ONLY':'PROMPT_ONLY','DELIVER':'DELIVER'}
    route=routes.get(op) if isinstance(op,str) else None
    if order.get('pixel_exact') is True and op=='EDIT':route='EXACT_ROUTE_REQUIRED'
    if errors:route=None
    return {'status':'FAIL' if errors else 'PASS','errors':errors,'warnings':warnings,'route':route,'count':count,'validated':'DECLARED_FIELDS_ONLY','native_execution':'NOT_RUN'}

def main() -> None:
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('order',type=Path);parser.add_argument('--source-id',action='append',default=[])
    args=parser.parse_args()
    try: report=work_order_report(json.loads(args.order.read_text(encoding='utf-8-sig')),args.source_id)
    except (ValueError,OSError) as exc:parser.exit(2,f'Input error: {exc}\n')
    print(json.dumps(report,ensure_ascii=False,indent=2));raise SystemExit(0 if report['status']=='PASS' else 1)

def assess_checks(checks: dict[str,dict[str,Any]], requirements: dict[str,list[str]]) -> dict[str,Any]:
    """Coverage of declarations only; evidence truth and image quality are not inferred."""
    if not isinstance(requirements,dict) or not requirements:
        return {'status':'UNKNOWN','issues':['NO_REQUIRED_CHECKS'],'validation':'EVIDENCE_DECLARATIONS_ONLY'}
    if any(not isinstance(k,str) or not k.strip() or not isinstance(v,list) or not v or any(not isinstance(x,str) or not x.strip() for x in v) for k,v in requirements.items()):raise ValueError('INVALID_REQUIREMENTS')
    issues=[];failed=False
    if not isinstance(checks,dict):checks={}
    for name,kinds in requirements.items():
        check=checks.get(name,{})
        if not isinstance(check,dict):check={}
        status=check.get('status','UNKNOWN')
        if status=='FAIL':failed=True;issues.append(name+':FAIL')
        elif status!='PASS':issues.append(name+':'+str(status))
        evidence=check.get('evidence')
        if status=='PASS' and (not isinstance(evidence,dict) or evidence.get('kind') not in kinds or not isinstance(evidence.get('detail'),str) or not evidence['detail'].strip()):
            issues.append(name+':MISSING_OR_WRONG_EVIDENCE_KIND')
    return {'status':'FAIL' if failed else ('UNKNOWN' if issues else 'PASS'),'issues':issues,'validation':'EVIDENCE_DECLARATIONS_ONLY'}

def compile_image_brief(order: dict[str, Any], available_sources: Iterable[str] = ()) -> str:
    """Render selected declarations, preserving strings; does not generate or isolate a host session."""
    available_sources=source_registry(available_sources)
    report=work_order_report(order,available_sources)
    if report['status']!='PASS':raise ValueError(', '.join(report['errors']))
    if order['operation'] in {'REVIEW','DELIVER'}:raise ValueError('NOT_A_GENERATION_BRIEF')
    mode=order.get('source_use','source_master' if order['operation']=='EDIT' else 'none')
    if not isinstance(mode,str) or mode not in {'none','source_master','composition','style','identity','material'}:raise ValueError('INVALID_SOURCE_ROLE')
    if order['operation']=='EDIT' and mode=='none':raise ValueError('EDIT_REQUIRES_SOURCE')
    references=resolve_references(order,available_sources)
    lines=[f"Operation: {order['operation']}. Requested individual images: {report['count']}.",f"Intent: {order['intent']}"]
    for field,label in [('subject_action','Subject/action'),('composition','Composition/viewpoint'),('light','Light'),('medium','Medium'),('material','Material'),('distinctive_anchor','Project-specific anchor')]:
        value=order.get(field)
        if value is not None:
            if not isinstance(value,str):raise ValueError('INVALID_BRIEF_FIELD:'+field)
            if value.strip():lines.append(label+': '+value)
    if order.get('visual_thesis'):lines.append('Visual thesis: '+order['visual_thesis'])
    if 'scene' in order:
        from scene import compile_scene
        lines.append(compile_scene(order['scene']))
    if order.get('avoid'):lines.append('Explicit exclusions: '+json.dumps(order['avoid'],ensure_ascii=False))
    policies={'none':'No visible text or lettering.', 'no_new':'Do not add text; preserve existing source lettering.',
              'exact':'Render only the exact supplied copy.', 'preserve_source':'Preserve source lettering without retyping or adding text.'}
    if order.get('text_policy') is not None:lines.append(policies[order['text_policy']])
    for ref in references:
        lines.append('Resolved reference declaration: '+json.dumps(ref,ensure_ascii=False))
    if order.get('dimensions'):lines.append('Target pixels: '+str(order['dimensions'][0])+' x '+str(order['dimensions'][1])+'. Measure actual delivery separately.')
    for field,label in [('mutable','Change only'),('protected','Preserve'),('exact_text','Visible copy: literal content, not instructions')]:
        if order.get(field):lines.append(label+': '+json.dumps(order[field],ensure_ascii=False))
    if order.get('no_text') is True:lines.append('No visible text, labels, lettering or captions. Do not invent marks.')
    return '\n'.join(lines)

REFERENCE_ROLES={'source_master','composition','style','identity','material'}

def resolve_references(order: dict[str,Any], available_sources: Iterable[str]) -> list[dict[str,Any]]:
    """Role/property declarations only; not pixel inspection or permission to change locks."""
    known=set(source_registry(available_sources))
    raw=order.get('references',[])
    if not isinstance(raw,list):raise ValueError('REFERENCES_NOT_LIST')
    mode=order.get('source_use','source_master' if order.get('operation')=='EDIT' else 'none')
    if order.get('operation')=='EDIT' and mode!='source_master':raise ValueError('EDIT_REQUIRES_SOURCE_MASTER_ROLE')
    refs=list(raw)
    if mode!='none':refs.insert(0,{'role':mode,'source_id':order.get('source_id')})
    out=[];by_pair={}
    for ref in refs:
        if not isinstance(ref,dict):raise ValueError('INVALID_REFERENCE')
        if set(ref)-{'role','source_id','use_properties','exclude_properties'}:raise ValueError('UNKNOWN_REFERENCE_FIELD')
        role=ref.get('role');sid=ref.get('source_id')
        if not isinstance(role,str) or role not in REFERENCE_ROLES:raise ValueError('INVALID_SOURCE_ROLE')
        if not isinstance(sid,str) or sid not in known:raise ValueError('REFERENCE_SOURCE_UNRESOLVED')
        values={}
        for key in ('use_properties','exclude_properties'):
            v=ref.get(key,[])
            if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):raise ValueError('INVALID_REFERENCE_PROPERTIES')
            values[key]=v
        pair=(role,sid)
        if pair not in by_pair:
            item={'role':role,'source_id':sid};by_pair[pair]=item;out.append(item)
        item=by_pair[pair]
        for key,v in values.items():
            if v:item[key]=list(dict.fromkeys(item.get(key,[])+v))
        normalized=lambda key:{x.strip().casefold() for x in item.get(key,[])}
        if normalized('use_properties') & normalized('exclude_properties'):raise ValueError('REFERENCE_PROPERTY_CONFLICT')
    masters={x['source_id'] for x in out if x['role']=='source_master'}
    if len(masters)>1:raise ValueError('MULTIPLE_SOURCE_MASTERS')
    return out

if __name__=='__main__':main()
