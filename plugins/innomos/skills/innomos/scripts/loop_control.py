"""Bounded, single-writer loop ledger. No model calls, tools, or evaluators.

Validates coverage and file integrity, not whether a claimed measurement is true.
Stdlib only. Caller runs generation/search/tests and supplies their receipts.
"""
import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path
from datetime import datetime, timezone

ARMS = ('D', 'X', 'T')
VERSION = '3'  # 3: D's dream is frozen in its own step before the card


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False).encode('utf8')


def now():
    return datetime.now(timezone.utc).isoformat()


def text(value):
    return isinstance(value, str) and bool(value.strip())


def integer(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def read(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=unique)


def read_object(path):
    data = read(path)
    require(isinstance(data, dict), f'{Path(path).name} must hold a JSON object')
    return data


def plain(words):
    return '\n'.join(words.lstrip('\ufeff').splitlines()).strip()


def scene(path):
    return plain(Path(path).read_text(encoding='utf8'))


def carries_dream(state_path, artifact, ref):
    require(bool(ref), 'D slot needs its frozen dream')
    require(plain(artifact['design']['dream']) == scene(Path(state_path).parent/ref['path']), 'card must carry the frozen dream unchanged')


def write(path, state):
    # ponytail: one writer; use a database/lock only if concurrent hosts are needed.
    path = Path(path)
    temp = path.with_name(path.name+'.tmp')
    temp.write_text(json.dumps(state, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf8')
    os.replace(temp, path)


def reference(state_path, path):
    base = Path(state_path).resolve().parent
    path = Path(path)
    resolved = (path if path.is_absolute() else base/path).resolve()
    require(resolved.is_relative_to(base), 'artifact/evidence must stay inside run folder')
    require(resolved != Path(state_path).resolve(), 'ledger cannot be its own evidence')
    require(resolved.is_file(), 'artifact/evidence file missing')
    return {'path':resolved.relative_to(base).as_posix(), 'sha256':digest(resolved.read_bytes())}


def load(path):
    state = read(path)
    require(state['version'] in {'1','2',VERSION}, 'unsupported ledger version')
    require(digest(canonical(state['config'])) == state['config_sha256'], 'frozen config changed')
    plan = [{'id':f'R{r:03d}-{a}', 'round':r, 'arm':a}
            for r in range(1, state['config']['rounds']+1) for a in ARMS]
    require(len(state['rows']) <= len(plan), 'too many slots')
    for index, row in enumerate(state['rows']):
        require(row['id'] == plan[index]['id'], 'slot order or duplicate changed')
        require(row['status'] in {'EXECUTED','NOT_RUN'}, 'invalid slot status')
        for ref in [row.get('dream'), row.get('artifact'), row.get('receipt'), *row.get('evidence',[])]:
            if ref:
                require(reference(path,ref['path']) == ref, 'frozen artifact/receipt/evidence changed')
        require(bool(row.get('receipt')), 'closed slot needs its receipt')
        receipt = read(Path(path).parent/row['receipt']['path'])
        require(receipt.get('id') == row['id'] and receipt.get('status') == row['status'], 'ledger/receipt status mismatch')
        if row['status'] == 'EXECUTED':
            if state['version'] != '1':
                require(not any(r['status']=='NOT_RUN' for r in state['rows'][:index]), 'EXECUTED after NOT_RUN is blocked')
            require(bool(row.get('artifact')), 'executed slot needs frozen artifact')
            if state['version'] != '1':
                artifact = read(Path(path).parent/row['artifact']['path'])
                if state['version'] == VERSION and plan[index]['arm'] == 'D':
                    carries_dream(path, artifact, row.get('dream'))
                own = [r for r in state['rows'][:index] if r['id'].endswith('-'+plan[index]['arm'])]
                require(artifact.get('parent_id') == (own[-1]['id'] if own else None), 'own-arm feedback parent changed')
                if own:
                    previous = read(Path(path).parent/own[-1]['receipt']['path'])
                    require(text(artifact.get('feedback_used')) and artifact.get('feedback_digest') == digest(canonical(previous.get('feedback'))), 'feedback binding mismatch')
            checks = receipt['requirements']
            require(set(checks) == set(state['config']['brief']['requirements']), 'receipt requirement coverage changed')
            expected_evidence = [reference(path,c['evidence']) for c in checks.values() if c.get('evidence')]
            require(row.get('evidence',[]) == expected_evidence, 'ledger/receipt evidence mismatch')
            if state['version']!='1' and artifact.get('decision')=='VERIFY':
                require(receipt.get('evaluation_id')==artifact['check_id'], 'VERIFY evaluation id mismatch')
                require(artifact['check_id'] not in [read(Path(path).parent/r['receipt']['path']).get('evaluation_id') for r in own], 'VERIFY requires a new check id')
                old_paths={e['path'] for r in own for e in r.get('evidence',[])}
                require(any(e['path'] not in old_paths for e in expected_evidence), 'VERIFY requires new evidence reference')
            require(row.get('qualified') == all(c['status']=='PASS' for c in checks.values()), 'ledger/receipt qualification mismatch')
            require(row.get('usage') == receipt.get('usage'), 'ledger/receipt usage mismatch')
    if state.get('dream'):
        require(len(state['rows']) < len(plan) and state['dream']['id'] == plan[len(state['rows'])]['id'], 'dream slot mismatch')
        ref = state['dream']['artifact']
        require(reference(path,ref['path']) == ref, 'frozen dream changed')
    if state['pending']:
        require(len(state['rows']) < len(plan), 'pending after end')
        require(state['pending']['id'] == plan[len(state['rows'])]['id'], 'pending slot mismatch')
        ref = state['pending']['artifact']
        require(reference(path,ref['path']) == ref, 'pending artifact changed')
        if state['version'] == VERSION and plan[len(state['rows'])]['arm'] == 'D':
            carries_dream(path, read(Path(path).parent/ref['path']), (state.get('dream') or {}).get('artifact'))
    return state


def init(path, brief, rounds, words=1200, tools=8, context='SHARED'):
    path = Path(path)
    require(not path.exists(), 'ledger exists; resume instead of overwrite')
    require(integer(rounds,1,20), 'rounds must be integer 1..20; chunk larger requests explicitly')
    require(integer(words,1,100000) and integer(tools,0,10000), 'invalid per-slot budget')
    require(context in {'SHARED','SEPARATE'}, 'declare context mode')
    require(isinstance(brief,dict) and text(brief.get('problem')) and text(brief.get('effect')), 'brief needs problem/effect')
    requirements = brief.get('requirements')
    require(isinstance(requirements,dict) and bool(requirements) and
            all(text(k) and text(v) for k,v in requirements.items()), 'brief needs named hard requirements')
    require(isinstance(brief.get('source_packet',[]),list), 'source_packet must be list')
    config = {'brief':brief,'rounds':rounds,'arms':list(ARMS), 'context':context,
              'limits':{'artifact_receipt_words':words,'reported_tool_calls':tools}}
    state = {'version':VERSION,'created_utc':now(),'config':config,
             'config_sha256':digest(canonical(config)), 'rows':[], 'dream':None, 'pending':None}
    path.parent.mkdir(parents=True,exist_ok=True)
    write(path,state)
    return status(path)


def next_slot(path):
    state = load(path)
    index = len(state['rows'])
    if index == state['config']['rounds']*3:
        return None
    arm = ARMS[index%3]
    own = [r for r in state['rows'] if r['id'].endswith('-'+arm)]
    previous = read(Path(path).parent/own[-1]['receipt']['path']) if own else None
    return {'id':f'R{index//3+1:03d}-{arm}', 'round':index//3+1, 'arm':arm,
            'phase':'BLOCKED' if state['version']!='1' and any(r['status']=='NOT_RUN' for r in state['rows']) else 'RECORD' if state['pending'] else
                     'DREAM' if state['version']==VERSION and arm=='D' and not state['dream'] else 'GENERATE',
            'parent_id':own[-1]['id'] if own else None,
            'previous_receipt':own[-1]['receipt'] if own else None,
            'previous_artifact':own[-1].get('artifact') if own else None,
            'previous_feedback_digest':digest(canonical(previous.get('feedback'))) if previous else None}


def dream(path, dream_path):
    state, slot = load(path), next_slot(path)
    require(slot is not None and slot['phase'] != 'BLOCKED', 'slot finished, or NOT_RUN blocks this ledger')
    require(slot['arm'] == 'D' and state['version'] == VERSION, 'only a D slot in a version 3 ledger freezes a dream')
    require(slot['phase'] == 'DREAM', 'dream already frozen for this slot')
    ref = reference(path,dream_path)
    words = len(scene(Path(path).parent/ref['path']).split())
    require(words > 0, 'dream is empty')
    limit = state['config']['limits']['artifact_receipt_words']//2
    require(words <= limit, f'dream may use {limit} words, half the slot budget, so the card and receipt still fit')
    state['dream'] = {'id':slot['id'], 'artifact':ref, 'frozen_utc':now()}
    write(path,state)
    return state['dream']


def freeze(path, artifact_path):
    state, slot = load(path), next_slot(path)
    require(slot is not None and state['pending'] is None, 'slot finished or already frozen')
    require(slot['phase'] != 'BLOCKED', 'NOT_RUN blocks further generation in this ledger')
    ref = reference(path,artifact_path)
    require(slot['phase'] != 'DREAM', 'freeze the dream before the card')
    artifact = read_object(Path(path).parent/ref['path'])
    require(artifact.get('id') == slot['id'], 'wrong artifact slot')
    require(artifact.get('parent_id') == slot['parent_id'], 'wrong or missing own-arm parent')
    if slot['round'] > 1:
        require(text(artifact.get('feedback_used')), 'later round must cite actual feedback used')
        if state['version'] != '1':
            require(artifact.get('feedback_digest') == slot['previous_feedback_digest'], 'wrong or missing own-arm feedback digest')
    require(isinstance(artifact.get('card'),dict) and bool(artifact['card']), 'neutral candidate card missing')
    if state['version'] != '1':
        require(artifact.get('decision') in {'EXPLORE','REVISE','VERIFY'}, 'missing exploration decision')
        if artifact['decision'] == 'VERIFY':
            require(text(artifact.get('no_change_reason')) and text(artifact.get('check_id')), 'VERIFY needs no-change reason and new check id')
        else:
            require(text(artifact.get('mechanism_delta')), 'EXPLORE/REVISE needs concrete mechanism delta')
    require(isinstance(artifact.get('design'),dict) and bool(artifact['design']), 'method artifact missing')
    if slot['arm'] == 'D':
        require(text(artifact['design'].get('dream')), 'D dream artifact missing')
        if state['version'] == VERSION:
            carries_dream(path, artifact, state['dream']['artifact'])
    require(len(canonical(artifact).decode('utf8').split()) <= state['config']['limits']['artifact_receipt_words'], 'artifact word budget exceeded')
    state['pending'] = {'id':slot['id'], 'artifact':ref, 'frozen_utc':now()}
    write(path,state)
    return state['pending']


def record(path, receipt_path):
    state, slot = load(path), next_slot(path)
    require(slot is not None, 'all requested slots already closed')
    ref = reference(path,receipt_path)
    receipt = read_object(Path(path).parent/ref['path'])
    require(receipt.get('id') == slot['id'], 'wrong receipt slot or duplicate')
    outcome = receipt.get('status')
    require(outcome in {'EXECUTED','NOT_RUN'}, 'invalid receipt status')
    row = {'id':slot['id'],'status':outcome,'receipt':ref,'recorded_utc':now(),
           'artifact':state['pending']['artifact'] if state['pending'] else None}
    if state.get('dream'):
        row['dream'] = state['dream']['artifact']
    if outcome == 'NOT_RUN':
        require(text(receipt.get('reason')), 'NOT_RUN needs a concrete reason')
    else:
        require(slot['phase'] != 'BLOCKED', 'NOT_RUN blocks later EXECUTED in this ledger')
        require(state['pending'] is not None, 'freeze candidate before tests/record')
        require(text(receipt.get('feedback')), 'actual feedback missing')
        checks = receipt.get('requirements')
        require(isinstance(checks,dict) and set(checks) == set(state['config']['brief']['requirements']), 'must cover every frozen requirement exactly')
        evidence = []
        for check in checks.values():
            require(isinstance(check,dict) and check.get('status') in {'PASS','FAIL','UNKNOWN','NOT_RUN'} and text(check.get('detail')), 'requirement needs status and basis')
            if check['status'] in {'PASS','FAIL'}:
                require(text(check.get('evidence')), 'PASS/FAIL requires an evidence file')
            if check.get('evidence'):
                evidence.append(reference(path,check['evidence']))
        prior = receipt.get('prior_art')
        require(isinstance(prior,dict) and prior.get('status') in {'CHECKED','UNKNOWN'} and
                isinstance(prior.get('sources'),list) and text(prior.get('difference')), 'prior-art coverage missing')
        if prior['status'] == 'CHECKED':
            require(bool(prior['sources']) and all(text(s) for s in prior['sources']), 'checked prior art needs actual source references')
        usage = receipt.get('usage')
        require(isinstance(usage,dict), 'usage missing')
        calls = usage.get('tool_calls')
        tokens = usage.get('tokens')
        seconds = usage.get('wall_seconds')
        require(calls is None or integer(calls,0,state['config']['limits']['reported_tool_calls']), 'reported tool budget exceeded/invalid')
        require(tokens is None or integer(tokens,0,10**12), 'invalid token usage')
        require(seconds is None or (type(seconds) in {int,float} and math.isfinite(seconds) and seconds >= 0), 'invalid elapsed time')
        artifact = read(Path(path).parent/row['artifact']['path'])
        if state['version'] != '1' and artifact.get('decision') == 'VERIFY':
            require(receipt.get('evaluation_id') == artifact['check_id'], 'VERIFY evaluation id mismatch')
            own = [r for r in state['rows'] if r['id'].endswith('-'+slot['arm'])]
            previous_ids = [read(Path(path).parent/r['receipt']['path']).get('evaluation_id') for r in own]
            require(artifact['check_id'] not in previous_ids, 'VERIFY requires a new check id')
            old_paths = {e['path'] for r in own for e in r.get('evidence',[])}
            require(any(e['path'] not in old_paths for e in evidence), 'VERIFY requires new evidence reference')
        words = len((canonical(artifact)+canonical(receipt)).decode('utf8').split())
        require(words <= state['config']['limits']['artifact_receipt_words'], 'artifact+receipt word budget exceeded')
        row.update(evidence=evidence, words=words, usage=usage,
                   frozen_utc=state['pending']['frozen_utc'],
                   qualified=all(c['status']=='PASS' for c in checks.values()))
    state['rows'].append(row)
    state['pending'] = None
    state['dream'] = None
    write(path,state)
    return status(path)


def status(path):
    state = load(path)
    rows = state['rows']
    total = state['config']['rounds']*3
    executed = sum(r['status']=='EXECUTED' for r in rows)
    result = 'COMPLETE' if executed == total else 'PARTIAL' if len(rows)==total else 'IN_PROGRESS'
    if state['version']!='1' and len(rows)<total and any(r['status']=='NOT_RUN' for r in rows):
        result = 'BLOCKED'
    return {'status':result, 'requested_rounds':state['config']['rounds'],
            'planned_slots':total,'closed':len(rows),'executed':executed,
            'not_run':sum(r['status']=='NOT_RUN' for r in rows),
            'completed_rounds':sum(all(r['status']=='EXECUTED' for r in rows[n:n+3])
                for n in range(0,len(rows)-2,3)),
            'qualified':sum(bool(r.get('qualified')) for r in rows),
            'qualification_scope':'Reported technical checks only; not invention novelty or independent attestation',
            'feedback_integrity':'EXACT_REFERENCE' if state['version']!='1' else 'LEGACY_TEXT_ONLY',
            'usage':{'artifact_receipt_words':sum(r.get('words',0) for r in rows),
                     'reported_tool_calls':sum(r.get('usage',{}).get('tool_calls') or 0 for r in rows),
                     'unmeasured_tool_slots':sum(r['status']=='EXECUTED' and r['usage'].get('tool_calls') is None for r in rows)},
            'next':next_slot(path), 'context':state['config']['context']}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['init','next','dream','freeze','record','status'])
    parser.add_argument('state',type=Path)
    parser.add_argument('document',type=Path,nargs='?')
    parser.add_argument('--rounds',type=int,default=1)
    parser.add_argument('--words',type=int,default=1200)
    parser.add_argument('--tools',type=int,default=8)
    parser.add_argument('--context',choices=['SHARED','SEPARATE'],default='SHARED')
    args = parser.parse_args()
    try:
        require((args.document is not None) == (args.operation in {'init','dream','freeze','record'}), 'document required for init/dream/freeze/record only')
        if args.operation == 'init':
            result = init(args.state,read(args.document),args.rounds,args.words,args.tools,args.context)
        elif args.operation == 'dream': result = dream(args.state,args.document)
        elif args.operation == 'freeze': result = freeze(args.state,args.document)
        elif args.operation == 'record': result = record(args.state,args.document)
        elif args.operation == 'next': result = next_slot(args.state)
        else: result = status(args.state)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'status':'ERROR','reason':str(exc)},ensure_ascii=False))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
