#!/usr/bin/env python3
"""Read-only, local cycle/receipt consistency checks; no model calls or writes.

This validates supplied records, paths and hashes. It does not authenticate
user permission, host receipts, test honesty, model behavior or causal claims.
The calling host runs an already authorized workflow; this is not a scheduler.
Python 3.10+, standard library only. Run outside the target with local records.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

MAX_RECORD = 1024 * 1024
MAX_EVIDENCE = 64 * 1024 * 1024
MODES = {'CONVERT', 'CREATE', 'AUDIT', 'HARDEN', 'PROJECT', 'ROUTING'}
BASES = {'executed_test', 'read_primary_source', 'observed_host_result',
         'user_report', 'model_inference'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_relative(value):
    require(isinstance(value, str) and bool(value), 'relative_path_required')
    require('\\' not in value and ':' not in value and
            all(ord(c) >= 32 and ord(c) != 127 for c in value), 'unsafe_path')
    p = PurePosixPath(value)
    require(not p.is_absolute() and all(x not in {'', '.', '..'} for x in value.split('/')),
            'unsafe_path')
    return p


def read_bound(ref, base):
    require(isinstance(ref, dict), 'bound_reference_required')
    relative = safe_relative(ref.get('path'))
    p = base.joinpath(*relative.parts)
    for ancestor in [p, *p.parents]:
        if ancestor == base:
            break
        require(not ancestor.is_symlink(), 'symlink_evidence_not_allowed')
    require(p.resolve().is_relative_to(base.resolve()) and p.is_file(), 'evidence_missing_or_outside_run')
    require(p.stat().st_size <= MAX_EVIDENCE, 'evidence_too_large')
    raw = p.read_bytes()
    require(digest(raw) == ref.get('sha256'), 'evidence_hash_mismatch')
    return ref['sha256']


def result(decision, status='PASS', **extra):
    return {'status': status, 'decision': decision,
            'scope': 'LOCAL_RECORD_CONSISTENCY_NOT_AUTHENTICATION',
            'external_write_allowed': False, 'native_behavior': 'NOT_RUN', **extra}


def cycle(record, base):
    require(isinstance(record, dict), 'object_required')
    mode = record.get('operation')
    require(mode in MODES, 'invalid_operation')
    limit, number = record.get('max_cycles', 1), record.get('cycle', 1)
    require(type(limit) is int and 1 <= limit <= 3, 'max_cycles_must_be_1_to_3')
    require(type(number) is int and number >= 1, 'positive_cycle_required')
    history = record.get('history', [])
    require(isinstance(history, list) and len(history) == number - 1, 'incomplete_history')
    for i, entry in enumerate(history, 1):
        require(isinstance(entry, dict) and entry.get('cycle') == i, 'history_order')
        require(isinstance(entry.get('candidate_sha256'), str) and
                re.fullmatch(r'[0-9a-fA-F]{64}', entry['candidate_sha256']), 'history_digest_required')
    subject = read_bound(record.get('candidate'), base)
    findings = record.get('findings', [])
    require(isinstance(findings, list), 'findings_array_required')
    # No authorization follows from AUDIT, a successful checksum, or a method label.
    if mode == 'AUDIT':
        return result('STOP_READ_ONLY')
    if number > limit:
        return result('STOP_BUDGET')
    if not findings:
        return result('STOP_NO_MATERIAL_FINDING')
    if any(entry['candidate_sha256'].lower() == subject for entry in history):
        return result('STOP_UNCHANGED_CANDIDATE')
    releases = record.get('release_guard')
    if releases is not None:
        require(isinstance(releases, dict), 'release_guard_object_required')
        if not releases.get('observed') or releases.get('observed') != releases.get('current'):
            return result('STOP_REFRESH_SOURCE', 'REVIEW')
    approved = record.get('authorized_paths', [])
    planned = record.get('planned_paths', [])
    require(isinstance(approved, list) and isinstance(planned, list), 'path_lists_required')
    for p in approved + planned:
        safe_relative(p)
    if not planned or not set(planned).issubset(set(approved)):
        return result('NEEDS_SCOPED_AUTHORIZATION', 'REVIEW')
    ids = set()
    unresolved = False
    for finding in findings:
        require(isinstance(finding, dict) and isinstance(finding.get('id'), str) and
                bool(finding['id'].strip()) and finding['id'] not in ids, 'unique_finding_id_required')
        ids.add(finding['id'])
        require(finding.get('basis') in BASES, 'unknown_evidence_basis')
        require(finding.get('subject_sha256') == subject, 'finding_bound_to_other_candidate')
        read_bound(finding.get('evidence'), base)
        unresolved |= finding['basis'] in {'user_report', 'model_inference'}
    if unresolved:
        return result('NEEDS_DECIDING_EVIDENCE', 'REVIEW')
    return result('LOCAL_PATCH_RECORD_ELIGIBLE',
                  planned_paths=planned,
                  warning='Caller must verify meaning and real authorization; no patch is applied.')


def receipt(record, base):
    """Bind a claimed observation to exact inputs. Never upgrade it to host proof."""
    require(isinstance(record, dict), 'object_required')
    subject = read_bound(record.get('candidate'), base)
    contract = read_bound(record.get('contract'), base)
    observation = record.get('observation')
    require(isinstance(observation, dict), 'observation_required')
    require(observation.get('candidate_sha256') == subject, 'receipt_wrong_package')
    require(observation.get('contract_sha256') == contract, 'receipt_wrong_contract')
    expected, actual = record.get('expected_skills'), observation.get('skills')
    require(isinstance(expected, list) and expected and
            all(isinstance(x, str) and x for x in expected) and
            len(expected) == len(set(expected)), 'expected_skills_required')
    require(isinstance(actual, list) and all(isinstance(x, str) for x in actual) and
            sorted(actual) == sorted(expected), 'receipt_skill_set_mismatch')
    require(observation.get('kind') in {'SYNTHETIC', 'HOST_RESPONSE'}, 'observation_kind_required')
    require(all(isinstance(observation.get(k), str) and observation[k].strip()
                for k in ('observed_at', 'environment', 'outcome')), 'observation_context_required')
    read_bound(observation.get('evidence'), base)
    return result('SYNTHETIC_ONLY' if observation['kind'] == 'SYNTHETIC'
                  else 'BINDING_MATCH_NOT_ATTESTATION',
                  creator_acceptance='NOT_ATTESTED_BY_THIS_SCRIPT',
                  warning='Read the raw response and verify provenance externally; hashes cannot prove its truth.')


def read_record(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_RECORD,
            'regular_bounded_record_required')
    def pairs(entries):
        d = {}
        for key, value in entries:
            require(key not in d, 'duplicate_json_key')
            d[key] = value
        return d
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pairs,
                      parse_constant=lambda v: (_ for _ in ()).throw(ValueError('nonfinite_json')))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation', choices=['cycle', 'receipt'])
    p.add_argument('record', type=Path)
    args = p.parse_args()
    try:
        data = read_record(args.record)
        answer = (cycle if args.operation == 'cycle' else receipt)(data, args.record.parent.resolve())
    except (OSError, ValueError, TypeError, KeyError) as exc:
        answer = result('STOP_INVALID_RECORD', 'FAIL', error=str(exc))
    print(json.dumps(answer, ensure_ascii=False, indent=2))
    return {'PASS': 0, 'REVIEW': 3, 'FAIL': 1}[answer['status']]


if __name__ == '__main__':
    raise SystemExit(main())
