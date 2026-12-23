"""petMOS local, single-writer production queue. No network or generation calls.

The host supplies truthful dispatch/review/turn records. Checksums detect drift,
not malicious forgery. Files stay inside a user-selected run directory.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any

POLICIES = {'FROZEN', 'TRANSFORM_ONLY', 'GENERATIVE_ZONE', 'DERIVED'}
STATES = {'PENDING', 'RESERVED', 'GENERATED', 'ACCEPTED', 'FAILED', 'STALE'}
ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$')
MAX_BYTES = 64 * 1024 * 1024

class QueueError(ValueError):
    pass

def require(condition: bool, message: str) -> None:
    if not condition:
        raise QueueError(message)

def integer(value: Any, minimum: int = 0, maximum: int = 100000) -> bool:
    return type(value) is int and minimum <= value <= maximum

def canonical(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(',', ':')).encode('utf8')

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def read_json(path: Path) -> Any:
    require(path.stat().st_size <= MAX_BYTES, 'JSON input too large')
    def pairs(items):
        out = {}
        for k, v in items:
            require(k not in out, 'Duplicate JSON key')
            out[k] = v
        return out
    def bad_number(value):
        raise QueueError('Non-finite JSON number: ' + value)
    return json.loads(path.read_text(encoding='utf8'), object_pairs_hook=pairs,
                      parse_constant=bad_number)

def safe_path(root: Path, relative: str, must_exist: bool = True) -> Path:
    require(isinstance(relative, str) and bool(relative), 'Empty path')
    require('\\' not in relative and ':' not in relative and '\x00' not in relative,
            'Unsafe path spelling')
    rel = Path(relative)
    require(not rel.is_absolute() and '..' not in rel.parts, 'Path escapes run')
    root = root.resolve()
    p = root / rel
    q = root
    for component in rel.parts:
        q = q / component
        require(not q.is_symlink(), 'Symlinks are not allowed inside the run')
    require(p.resolve().is_relative_to(root), 'Path escapes run')
    if must_exist:
        require(p.is_file(), 'Missing regular file: ' + relative)
        require(p.stat().st_size <= MAX_BYTES, 'File too large: ' + relative)
    return p

def file_ref(root: Path, relative: str) -> dict:
    p = safe_path(root, relative)
    return {'path': p.resolve().relative_to(root.resolve()).as_posix(), 'sha256': digest(p.read_bytes()), 'bytes': p.stat().st_size}

def atomic_json(path: Path, data: Any) -> None:
    require(not path.is_symlink(), 'Refusing symlink destination')
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    fd, tmp = tempfile.mkstemp(prefix='.' + path.name, dir=str(path.parent))
    try:
        with os.fdopen(fd, 'w', encoding='utf8') as f:
            f.write(body)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def validate_plan(plan: dict) -> None:
    require(isinstance(plan, dict) and plan.get('schema_version') == 1, 'Plan schema must be 1')
    require(isinstance(plan.get('character_id'), str) and ID.fullmatch(plan['character_id']), 'Invalid character ID')
    budget = plan.get('budget', {})
    require(isinstance(budget, dict), 'Budget must be an object')
    for name, lo, hi in [('per_turn', 1, 10), ('per_call', 1, 10), ('total', 1, 10000), ('repair_reserve', 0, 9)]:
        require(integer(budget.get(name), lo, hi), 'Invalid budget.' + name)
    require(budget['repair_reserve'] < budget['per_turn'], 'Repair reserve leaves no new-work capacity')
    require(budget.get('limit_basis') in {'USER_REPORTED', 'OBSERVED', 'DOCUMENTED'}, 'Record limit evidence class')
    require(isinstance(plan.get('assets'), list) and len(plan['assets']) <= 1000, 'Invalid assets')
    assets = {}
    for a in plan['assets']:
        require(isinstance(a, dict) and isinstance(a.get('id'), str) and ID.fullmatch(a['id']), 'Invalid asset ID')
        require(a['id'] not in assets, 'Duplicate asset ID')
        require(a.get('policy') in POLICIES, 'Unknown edit policy')
        require(a.get('approved') is True and isinstance(a.get('approval_evidence'), str)
                and bool(a['approval_evidence'].strip()), 'Source requires actual approval provenance')
        require(isinstance(a.get('sha256'), str) and re.fullmatch('[0-9a-f]{64}', a['sha256']), 'Source SHA-256 missing')
        require(isinstance(a.get('path'), str), 'Source path missing')
        assets[a['id']] = a
    jobs = plan.get('jobs')
    require(isinstance(jobs, list) and 1 <= len(jobs) <= 512, 'Invalid job count')
    by_id = {}
    for j in jobs:
        require(isinstance(j, dict) and isinstance(j.get('id'), str) and ID.fullmatch(j['id']), 'Invalid job ID')
        require(j['id'] not in by_id and j['id'] not in assets, 'Duplicate job or asset ID')
        require(j.get('kind') in {'generate', 'derive'}, 'Invalid job kind')
        require(integer(j.get('outputs'), 1, 10), 'Invalid job output count')
        require(isinstance(j.get('depends_on'), list) and len(set(j['depends_on'])) == len(j['depends_on']), 'Bad dependencies')
        require(isinstance(j.get('requires_assets'), list), 'Missing reference list')
        require(all(a in assets for a in j['requires_assets']), 'Unknown reference asset')
        require(j.get('action') in {'new_art', 'edit', 'transform', 'compose'}, 'Unknown production action')
        if j['kind'] == 'generate':
            require(j['action'] in {'new_art', 'edit'}, 'Generation cannot satisfy a transform-only action')
            require(j['outputs'] <= min(budget['per_call'], budget['per_turn']-budget['repair_reserve']),
                    'A job cannot fit the frozen new-image allowance; split it or explicitly change the plan before starting')
        else:
            require(j['action'] in {'transform', 'compose'}, 'Derivation cannot invent character artwork')
        if j['action'] != 'new_art':
            require(bool(j['requires_assets'] or j['depends_on']), 'Editing/derivation needs an accessible source')
        require(isinstance(j.get('intent'), str) and bool(j['intent'].strip()), 'Missing job intent')
        by_id[j['id']] = j
    require(all(d in by_id for j in jobs for d in j['depends_on']), 'Unknown dependency')
    visiting, done = set(), set()
    def walk(k):
        require(k not in visiting, 'Dependency cycle')
        if k in done:
            return
        visiting.add(k)
        for d in by_id[k]['depends_on']:
            walk(d)
        visiting.remove(k)
        done.add(k)
    for k in by_id:
        walk(k)

class Run:
    def __init__(self, root: Path, data: dict):
        self.root, self.data = root.resolve(), data

    @classmethod
    def create(cls, root: Path, plan: dict) -> 'Run':
        root = Path(root).resolve()
        require(not (root/'queue.json').exists(), 'Existing run: resume, do not overwrite')
        validate_plan(plan)
        for a in plan['assets']:
            require(file_ref(root, a['path'])['sha256'] == a['sha256'], 'Source hash mismatch')
        data = {'schema_version': 1, 'revision': 0, 'plan': deepcopy(plan),
                'plan_sha256': digest(canonical(plan)), 'turn': None, 'turns': [],
                'total_spent': 0, 'dispatches': [],
                'jobs': {j['id']: {'status': 'PENDING', 'attempts': 0, 'outputs': [],
                                 'failure': None, 'qa': None} for j in plan['jobs']}}
        run = cls(root, data)
        run.save()
        return run

    @classmethod
    def load(cls, root: Path) -> 'Run':
        root = Path(root).resolve()
        envelope = read_json(safe_path(root, 'queue.json'))
        require(digest(canonical(envelope['data'])) == envelope['sha256'], 'Checkpoint checksum mismatch')
        data = envelope['data']
        require(data['schema_version'] == 1, 'Unsupported checkpoint version')
        require(digest(canonical(data['plan'])) == data['plan_sha256'], 'Frozen plan changed')
        validate_plan(data['plan'])
        require(set(data['jobs']) == {j['id'] for j in data['plan']['jobs']}, 'Job inventory changed')
        require(all(j['status'] in STATES for j in data['jobs'].values()), 'Unknown job status')
        run = cls(root, data)
        run.check_consistency()
        run.check_files()
        return run

    def save(self) -> None:
        self.data['revision'] += 1
        atomic_json(self.root/'queue.json', {'data': self.data, 'sha256': digest(canonical(self.data))})

    def check_files(self) -> None:
        for a in self.data['plan']['assets']:
            require(file_ref(self.root, a['path'])['sha256'] == a['sha256'], 'Approved source drift: ' + a['id'])
        for k, j in self.data['jobs'].items():
            if j['status'] in {'GENERATED', 'ACCEPTED'}:
                for ref in j['outputs']:
                    require(file_ref(self.root, ref['path']) == ref, 'Output drift: ' + k)
                if j['qa'] is not None:
                    require(file_ref(self.root, j['qa']['path']) == j['qa'], 'QA receipt drift: ' + k)
                if j.get('technical_report') is not None:
                    require(file_ref(self.root, j['technical_report']['path']) == j['technical_report'], 'Technical-report drift: ' + k)

    def check_consistency(self) -> None:
        """Cross-check counters against the recorded dispatch history, not just a hash."""
        d=self.data;specs=self.specs();budget=d['plan']['budget'];turns=d['turns']
        require(isinstance(turns,list) and len(turns)==len(set(turns)) and
                all(isinstance(t,str) and ID.fullmatch(t) for t in turns),'Invalid user-turn history')
        require(integer(d['revision'],1),'Invalid revision counter')
        if d['turn'] is None:
            require(not turns and not d['dispatches'],'Missing current user turn')
        else:
            require(turns and d['turn']['id']==turns[-1] and bool(d['turn'].get('evidence')),'Current turn/history mismatch')
        attempts={k:0 for k in specs};spent={t:0 for t in turns};new={t:0 for t in turns};total=0
        for number,dispatch in enumerate(d['dispatches'],1):
            require(dispatch['id']=='dispatch-'+str(number).zfill(4),'Dispatch order/identity mismatch')
            tid=dispatch['turn_id'];require(tid in spent,'Dispatch belongs to an unknown user turn')
            require(isinstance(dispatch['jobs'],list) and bool(dispatch['jobs']),'Empty dispatch')
            seen=set();call_cost=0
            for item in dispatch['jobs']:
                k=item['job_id'];require(k in specs and k not in seen,'Invalid duplicate dispatch job');seen.add(k)
                attempts[k]+=1;require(item['attempt']==attempts[k] and attempts[k]<=2,'Attempt history mismatch')
                spec=specs[k];cost=spec['outputs'] if spec['kind']=='generate' else 0
                require(item['outputs_requested']==spec['outputs'] and type(item['image_cost']) is int and item['image_cost']==cost,'Dispatch cost contradicts frozen plan')
                spent[tid]+=cost;total+=cost;call_cost+=cost
                if item['attempt']==1:new[tid]+=cost
                for ref in item.get('preflight', {}).values():
                    require(file_ref(self.root, ref['path']) == ref, 'Dispatch preflight drift: '+k)
                result=item.get('result')
                if result is not None:
                    require(isinstance(result.get('outputs'),list),'Historical outputs missing')
                    for ref in result['outputs']:
                        require(file_ref(self.root,ref['path'])==ref,'Historical output drift: '+k)
                for ref in item.get('acceptance',{}).values():
                    require(file_ref(self.root,ref['path'])==ref,'Historical acceptance artifact drift: '+k)
                for prior in item.get('prior_acceptances',[]):
                    for ref in prior.values():
                        require(file_ref(self.root,ref['path'])==ref,'Prior acceptance artifact drift: '+k)
            require(call_cost<=budget['per_call'],'Recorded dispatch exceeds per-call allowance')
        require(type(d['total_spent']) is int and d['total_spent']==total and total<=budget['total'],'Total-image counter/history mismatch')
        require(all(spent[t]<=budget['per_turn'] and new[t]<=budget['per_turn']-budget['repair_reserve'] for t in turns),'Recorded turn exceeds its allowance')
        if d['turn'] is not None:
            t=d['turn'];require(type(t['spent']) is int and type(t['new_spent']) is int and t['spent']==spent[t['id']] and t['new_spent']==new[t['id']],'User-turn counter/history mismatch')
        for k,j in d['jobs'].items():
            require(type(j['attempts']) is int and j['attempts']==attempts[k],'Job attempt counter/history mismatch: '+k)
            if not attempts[k]:
                require(j['status'] in {'PENDING','STALE'} and not j['outputs'],'Unattempted job has generated output')
                continue
            record=self.attempt_record(k)
            if j['status']=='RESERVED':require('result' not in record,'Unreconciled state has a result')
            else:
                require('result' in record and j['outputs']==record['result']['outputs'],'Current output/history mismatch')
            if j['status']=='ACCEPTED':
                require(record.get('acceptance')=={'qa':j['qa'],'technical_report':j.get('technical_report')},'Acceptance/history mismatch')

    def attempt_record(self, job_id: str) -> dict:
        attempt = self.data['jobs'][job_id]['attempts']
        for dispatch in reversed(self.data['dispatches']):
            for item in dispatch['jobs']:
                if item['job_id'] == job_id and item['attempt'] == attempt:
                    return item
        raise QueueError('Dispatch attempt missing')

    def historical_paths(self) -> set:
        return {ref['path'] for d in self.data['dispatches'] for j in d['jobs']
                for ref in j.get('result', {}).get('outputs', [])}

    def specs(self) -> dict:
        return {j['id']: j for j in self.data['plan']['jobs']}

    def begin_turn(self, turn_id: str, user_message_evidence: str) -> None:
        require(isinstance(turn_id, str) and bool(ID.fullmatch(turn_id)), 'Invalid turn ID')
        require(isinstance(user_message_evidence, str) and bool(user_message_evidence.strip()), 'Real user-message provenance required')
        require(turn_id not in self.data['turns'], 'Cannot reset the same or a previous user turn')
        require(not any(j['status'] == 'RESERVED' for j in self.data['jobs'].values()), 'Reconcile uncertain dispatch before a new budget')
        self.data['turns'].append(turn_id)
        self.data['turn'] = {'id': turn_id, 'evidence': user_message_evidence, 'spent': 0, 'new_spent': 0}
        self.save()

    def plan_next(self) -> dict:
        self.check_files()
        turn, budget = self.data['turn'], self.data['plan']['budget']
        if not turn:
            return {'ready': [], 'gate': 'NEEDS_ACTUAL_USER_TURN'}
        if any(j['status'] == 'RESERVED' for j in self.data['jobs'].values()):
            return {'ready': [], 'gate': 'RECONCILE_DISPATCH'}
        ready, held = [], []
        cost, new_cost = 0, 0
        for spec in self.data['plan']['jobs']:
            job = self.data['jobs'][spec['id']]
            if job['status'] not in {'PENDING', 'STALE'}:
                continue
            if job['attempts'] >= 2:
                held.append({'id':spec['id'], 'reason':'REPAIR_BUDGET_EXHAUSTED'})
                continue
            if not all(self.data['jobs'][d]['status'] == 'ACCEPTED' for d in spec['depends_on']):
                continue
            n = spec['outputs'] if spec['kind'] == 'generate' else 0
            is_new = job['attempts'] == 0
            if (turn['spent']+cost+n > budget['per_turn'] or
                cost+n > budget['per_call'] or self.data['total_spent']+cost+n > budget['total'] or
                (is_new and turn['new_spent']+new_cost+n > budget['per_turn']-budget['repair_reserve'])):
                held.append({'id':spec['id'], 'reason':'OUTPUT_IMAGE_BUDGET'})
                continue
            ready.append(spec['id']); cost += n
            if is_new:
                new_cost += n
        statuses = [j['status'] for j in self.data['jobs'].values()]
        gate = 'READY' if ready else 'COMPLETE' if all(s=='ACCEPTED' for s in statuses) else 'REVIEW_OR_REPAIR' if any(s in {'GENERATED','FAILED'} for s in statuses) else 'BUDGET_OR_DEPENDENCY'
        remaining=budget['total']-self.data['total_spent']
        pending_costs=[j['outputs'] for j in self.data['plan']['jobs'] if j['kind']=='generate' and self.data['jobs'][j['id']]['status'] in {'PENDING','STALE'}]
        if not ready and gate=='BUDGET_OR_DEPENDENCY' and pending_costs and min(pending_costs)>remaining:
            gate='TOTAL_BUDGET_EXHAUSTED'
        return {'ready':ready, 'image_cost':cost, 'held':held, 'gate':gate,
                'turn_spent':turn['spent'], 'total_spent':self.data['total_spent']}

    def reserve(self, job_ids: list[str]) -> str:
        require(isinstance(job_ids, list) and bool(job_ids) and len(set(job_ids))==len(job_ids), 'Select unique job IDs')
        ready = self.plan_next()['ready']
        require(all(k in ready for k in job_ids), 'Job not ready or image budget exceeded')
        specs = self.specs(); records = []
        # Local gate: the native image tool can still be called outside this helper.
        import importlib.util
        ms = importlib.util.spec_from_file_location('petmos_production', Path(__file__).with_name('production.py'))
        production = importlib.util.module_from_spec(ms); ms.loader.exec_module(production)
        checked = {k: production.verify_dispatch(self, k) for k in job_ids if specs[k]['kind'] == 'generate'}
        for k in job_ids:
            spec, job = specs[k], self.data['jobs'][k]
            n = spec['outputs'] if spec['kind']=='generate' else 0
            self.data['turn']['spent'] += n
            self.data['total_spent'] += n
            if job['attempts']==0:
                self.data['turn']['new_spent'] += n
            job['status']='RESERVED'; job['attempts'] += 1
            records.append({'job_id':k, 'attempt':job['attempts'], 'outputs_requested':spec['outputs'], 'image_cost':n, **({'preflight': checked[k]} if k in checked else {})})
        rid = 'dispatch-' + str(len(self.data['dispatches'])+1).zfill(4)
        self.data['dispatches'].append({'id':rid, 'turn_id':self.data['turn']['id'], 'jobs':records})
        self.save()  # Persist before the caller invokes image generation.
        return rid

    def record(self, job_id: str, output_paths: list[str], failure: str | None = None) -> None:
        job = self.data['jobs'][job_id]; spec = self.specs()[job_id]
        require(job['status']=='RESERVED', 'Only reconcile a reserved dispatch')
        require(isinstance(output_paths,list) and len(set(output_paths))==len(output_paths), 'Duplicate output paths')
        source_paths = {file_ref(self.root, a['path'])['path'] for a in self.data['plan']['assets']}
        used = self.historical_paths()
        refs = [file_ref(self.root, p) for p in output_paths]
        require(len({r['path'] for r in refs}) == len(refs), 'Aliased duplicate output paths')
        require(not any(r['path'] in source_paths or r['path'] in used or r['path']=='queue.json' for r in refs), 'Use new output paths; never overwrite sources or revisions')
        if failure is None:
            require(len(refs)==spec['outputs'], 'Partial/missing output requires explicit failure')
            status='GENERATED'
        else:
            require(isinstance(failure,str) and bool(failure.strip()), 'Failure reason required')
            require(len(refs)<=spec['outputs'], 'Unexpected extra outputs')
            status='FAILED'
        job.update(status=status, outputs=refs, failure=failure, qa=None, technical_report=None)
        self.attempt_record(job_id)['result'] = {'outputs':deepcopy(refs), 'failure':failure}
        self.save()

    def accept(self, job_id: str, qa_path: str) -> None:
        self.check_files()
        job=self.data['jobs'][job_id];spec=self.specs()[job_id]
        require(job['status']=='GENERATED', 'Only generated work can be accepted')
        require(all(self.data['jobs'][d]['status']=='ACCEPTED' for d in spec['depends_on']), 'Parent acceptance stale')
        qa=read_json(safe_path(self.root,qa_path))
        require(qa.get('job_id')==job_id, 'QA refers to another job')
        require(qa.get('outputs')==job['outputs'], 'QA does not bind to exact output bytes')
        require(qa.get('technical')=='PASS' and qa.get('visual')=='PASS', 'Both actual technical and visual checks must pass')
        require(isinstance(qa.get('technical_report'), str), 'A real technical-report artifact is required')
        tr_path = qa['technical_report']
        require(tr_path != qa_path and tr_path != 'queue.json', 'Invalid technical-report reference')
        tr = read_json(safe_path(self.root, tr_path))
        require(tr.get('ok') is True and tr.get('outputs') == job['outputs'], 'Technical report is stale, failed or unbound')
        require(isinstance(tr.get('checks'), dict) and bool(tr['checks']), 'Technical checks missing')
        def passed(value):
            return value is True or value == 'PASS' or (isinstance(value,dict) and value.get('status')=='PASS')
        require(all(passed(v) for v in tr['checks'].values()), 'An individual technical check failed or is unknown')
        require(isinstance(tr.get('scope'), str) and bool(tr['scope'].strip()), 'Technical scope missing')
        require(isinstance(qa.get('reviewer'),str) and bool(qa['reviewer'].strip()), 'Reviewer provenance required')
        require(isinstance(qa.get('evidence'),str) and bool(qa['evidence'].strip()), 'Concrete visual evidence required')
        if spec.get('user_gate',False):
            require(qa.get('user_approved') is True and bool(qa.get('user_message_evidence')), 'Required artistic approval missing')
        if spec['kind'] == 'generate':
            import importlib.util
            ms = importlib.util.spec_from_file_location('petmos_production', Path(__file__).with_name('production.py'))
            production = importlib.util.module_from_spec(ms); ms.loader.exec_module(production)
            production.verify_source_acceptance(self, job_id, qa)
        job.update(status='ACCEPTED',qa=file_ref(self.root,qa_path),technical_report=file_ref(self.root,tr_path))
        self.attempt_record(job_id)['acceptance'] = {'qa':deepcopy(job['qa']), 'technical_report':deepcopy(job['technical_report'])}
        self.save()

    def reject(self, job_id: str, reason: str) -> None:
        job = self.data['jobs'][job_id]
        require(job['status'] == 'GENERATED', 'Only unaccepted generated work can be rejected')
        require(isinstance(reason,str) and bool(reason.strip()), 'Concrete rejection reason required')
        job['status'] = 'FAILED'; job['failure'] = reason
        self.attempt_record(job_id)['rejection'] = reason
        self.save()

    def retry(self, job_id: str, strategy: str) -> None:
        job=self.data['jobs'][job_id]
        require(job['status']=='FAILED' and job['attempts']<2, 'Retry unavailable; change strategy or stop')
        require(isinstance(strategy,str) and bool(strategy.strip()), 'Explain the bounded correction')
        job['status']='PENDING';job['retry_strategy']=strategy;self.save()

    def invalidate(self, job_id: str, reason: str) -> list[str]:
        require(job_id in self.data['jobs'] and isinstance(reason,str) and bool(reason.strip()), 'Unknown job or missing reason')
        require(not any(j['status']=='RESERVED' for j in self.data['jobs'].values()), 'Reconcile dispatch before invalidation')
        affected={job_id}; changed=True
        while changed:
            changed=False
            for k,spec in self.specs().items():
                if k not in affected and any(d in affected for d in spec['depends_on']):
                    affected.add(k);changed=True
        for k in affected:
            self.data['jobs'][k]['status']='STALE'
            self.data['jobs'][k]['stale_reason']=reason
        self.save();return sorted(affected)

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation',choices=['init','turn','next','reserve','record','accept','reject','retry','invalidate'])
    p.add_argument('run',type=Path);p.add_argument('--file',type=Path);p.add_argument('--ids',nargs='+')
    p.add_argument('--id');p.add_argument('--evidence');p.add_argument('--paths',nargs='*',default=[])
    p.add_argument('--failure');p.add_argument('--reason')
    args=p.parse_args()
    try:
        if args.operation=='init':
            require(args.file is not None,'--file plan.json required');r=Run.create(args.run,read_json(args.file));result=r.plan_next()
        else:
            r=Run.load(args.run);result=None
            if args.operation=='turn':r.begin_turn(args.id,args.evidence)
            elif args.operation=='reserve':result={'reservation_id':r.reserve(args.ids)}
            elif args.operation=='record':r.record(args.id,args.paths,args.failure)
            elif args.operation=='accept':require(args.file is not None,'--file relative QA path required');r.accept(args.id,args.file.as_posix())
            elif args.operation=='reject':r.reject(args.id,args.reason)
            elif args.operation=='retry':r.retry(args.id,args.reason)
            elif args.operation=='invalidate':result={'invalidated':r.invalidate(args.id,args.reason)}
            if result is None:result=r.plan_next()
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'status':'BLOCKED','reason':str(exc)},ensure_ascii=False));return 2

if __name__=='__main__':
    raise SystemExit(main())
