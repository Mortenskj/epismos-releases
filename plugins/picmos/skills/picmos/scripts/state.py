"""Optional in-memory reduction of caller-bound user decisions. No persistence or approval creation.

These functions validate and reduce declarations. They do not authenticate the user,
read chat history, verify cited messages or prove that an image was approved.
"""
from __future__ import annotations
from copy import deepcopy
from contracts import source_registry


def _ordered(events):
    if not isinstance(events,list):raise ValueError('EVENT_LIST_REQUIRED')
    seqs=set();out=[]
    for e in events:
        if not isinstance(e,dict) or type(e.get('sequence')) is not int or e['sequence']<0:raise ValueError('SEQUENCE_REQUIRED')
        if e['sequence'] in seqs:raise ValueError('DUPLICATE_SEQUENCE')
        seqs.add(e['sequence']);out.append(e)
    return sorted(out,key=lambda e:e['sequence'])


def select_approved_source(events,available_sources):
    """Latest still-approved source; newer rejected/candidate records do not displace it."""
    known=set(source_registry(available_sources));state={}
    for e in _ordered(events):
        if e.get('actor')!='user':continue
        sid=e.get('source_id');status=e.get('status')
        if not isinstance(sid,str) or not sid:raise ValueError('SOURCE_ID_REQUIRED')
        if status not in ['approved','rejected','candidate']:raise ValueError('INVALID_SOURCE_STATE')
        if not isinstance(e.get('evidence'),str) or not e['evidence'].strip():raise ValueError('USER_DECISION_EVIDENCE_REQUIRED')
        state[sid]=e
    approved=[e for e in state.values() if e['status']=='approved']
    if not approved:return {'status':'UNKNOWN','source_id':None,'reason':'NO_USER_APPROVED_SOURCE'}
    selected=max(approved,key=lambda e:e['sequence'])
    if selected['source_id'] not in known:return {'status':'BLOCKED','source_id':selected['source_id'],'reason':'APPROVED_SOURCE_UNAVAILABLE'}
    return {'status':'RESOLVED_DECLARATION','source_id':selected['source_id'],'evidence':selected['evidence'],'approval_authenticity':'CALLER_MUST_VERIFY'}


def reduce_locks(events):
    """Latest explicit user decision on each dimension wins, not a global reset."""
    locks={}
    for e in _ordered(events):
        if e.get('actor')!='user':continue
        field=e.get('field');action=e.get('action')
        if not isinstance(field,str) or not field.strip():raise ValueError('FIELD_REQUIRED')
        if not isinstance(e.get('evidence'),str) or not e['evidence'].strip():raise ValueError('USER_DECISION_EVIDENCE_REQUIRED')
        if action=='set':
            if 'value' not in e:raise ValueError('LOCK_VALUE_REQUIRED')
            locks[field]={'value':deepcopy(e['value']),'evidence':e['evidence'],'sequence':e['sequence']}
        elif action=='unlock':locks.pop(field,None)
        else:raise ValueError('INVALID_LOCK_ACTION')
    return locks
