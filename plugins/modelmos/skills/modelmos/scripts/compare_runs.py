#!/usr/bin/env python3
"""Offline paired modelMOS receipt checker (stdlib only).

Does not call models or assert correctness of user-provided evidence.
Reports descriptive paired outcomes; no statistical noninferiority claim.
"""
import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED = {
    'study_id', 'task_family', 'case_id', 'trial_id', 'split', 'arm',
    'environment_id', 'acceptance_id', 'data_kind', 'model_requested',
    'effort_requested', 'model_observed', 'effort_observed',
    'accepted', 'critical_failure', 'total_tokens', 'whole_task_metered',
    'evidence_ref',
}


STAGES = ('route', 'skill_loaded', 'tool_result', 'delivered')
STAGE_VALUES = ('PASS', 'FAIL', 'NOT_RUN', 'UNKNOWN', 'NOT_APPLICABLE')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonblank(value):
    return type(value) is str and bool(value.strip())


def valid_number(value):
    return (type(value) in (int, float) and 0 <= value <= sys.float_info.max
            and (type(value) is int or math.isfinite(value)))


def validate_records(records):
    """Validate all entry paths. IDs are claims; no files/URLs in receipts are opened."""
    require(type(records) in (list, tuple) and bool(records), 'no records supplied')
    for idx, row in enumerate(records, 1):
        require(isinstance(row, dict), f'line {idx}: not an object')
        missing = REQUIRED - row.keys()
        require(not missing, f'line {idx}: missing fields {sorted(missing)}')
        for key in ('study_id', 'task_family', 'case_id', 'trial_id', 'split', 'arm',
                    'environment_id', 'acceptance_id', 'data_kind', 'model_requested',
                    'effort_requested'):
            require(nonblank(row[key]), f'line {idx}: invalid {key}')
        require(row['split'] in ('calibration', 'holdout'), f'line {idx}: bad split')
        require(row['data_kind'] in ('SYNTHETIC', 'OBSERVED'), f'line {idx}: bad data_kind')
        for key in ('model_observed', 'effort_observed', 'evidence_ref'):
            require(row[key] is None or nonblank(row[key]), f'line {idx}: invalid {key}')
        require(type(row['accepted']) is bool or row['accepted'] is None, f'line {idx}: bad accepted')
        require(type(row['critical_failure']) is bool or row['critical_failure'] is None,
                f'line {idx}: bad critical_failure')
        require(type(row['whole_task_metered']) is bool, f'line {idx}: bad whole_task_metered')
        require(row['total_tokens'] is None or (type(row['total_tokens']) is int and 0 <= row['total_tokens'] <= 2**63-1),
                f'line {idx}: bad total_tokens')
        if row['data_kind'] == 'OBSERVED':
            require(nonblank(row['evidence_ref']), f'line {idx}: observed row needs a trace reference')
        if 'total_money' in row:
            require(row['total_money'] is None or valid_number(row['total_money']),
                    f'line {idx}: invalid total_money')
            require(row['total_money'] is None or nonblank(row.get('currency')),
                    f'line {idx}: currency required for money')
        require(not (row['accepted'] is True and row['critical_failure'] is True),
                f'line {idx}: accepted result cannot have a critical failure')
        if 'stages' in row:
            stages = row['stages']
            require(isinstance(stages, dict) and set(stages) == set(STAGES)
                    and all(value in STAGE_VALUES for value in stages.values())
                    and stages['delivered'] != 'NOT_APPLICABLE', f'line {idx}: invalid stages')
            require(not (row['accepted'] is True and stages['delivered'] in ('FAIL', 'NOT_RUN')),
                    f'line {idx}: accepted result was not delivered')
    return records


def strict_json(raw, where):
    def unique(pairs):
        value = {}
        for key, field in pairs:
            require(key not in value, f'{where}: duplicate key {key}')
            value[key] = field
        return value
    def invalid_constant(value):
        raise ValueError(f'{where}: non-finite JSON constant {value}')
    try:
        return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_constant)
    except json.JSONDecodeError as exc:
        raise ValueError(f'{where}: invalid JSON: {exc.msg}') from exc
    except RecursionError as exc:
        raise ValueError(f'{where}: JSON nesting exceeds the parser limit') from exc


def load_records(path):
    records = []
    for idx, raw in enumerate(Path(path).read_text(encoding='utf-8-sig').splitlines(), 1):
        if raw.strip():
            records.append(strict_json(raw, f'line {idx}'))
    return validate_records(records)


def load_cases(path):
    """Read the case list frozen before the runs. Returns (cases, SHA-256 of its bytes)."""
    raw = Path(path).read_bytes()
    return strict_json(raw.decode('utf-8-sig'), 'frozen cases'), hashlib.sha256(raw).hexdigest()


def planned_trials(cases, study):
    """(case_id, trial_id) -> frozen case. A run that is not in here was not planned."""
    require(isinstance(cases, dict) and type(cases.get('cases')) is list and cases['cases'],
            'frozen cases: a nonempty cases list is required')
    require(cases.get('study_id') == study, 'frozen cases belong to another study')
    planned, seen = {}, set()
    for case in cases['cases']:
        require(isinstance(case, dict) and all(nonblank(case.get(k)) for k in ('case_id', 'acceptance_id')),
                'frozen cases: case_id and acceptance_id are required')
        require(case.get('split') in ('calibration', 'holdout'), 'frozen cases: bad split')
        require(case['case_id'] not in seen, 'frozen cases: duplicate case ' + case['case_id'])
        seen.add(case['case_id'])
        trials = case.get('trials')
        require(type(trials) is list and trials and all(nonblank(x) for x in trials)
                and len(set(trials)) == len(trials), 'frozen cases: distinct trial ids are required')
        for trial in trials:
            planned[(case['case_id'], trial)] = case
    return planned


def finite_sum(values):
    try:
        result = math.fsum(values)
    except (OverflowError, ValueError) as exc:
        raise ValueError('money total is not finite') from exc
    require(math.isfinite(result), 'money total is not finite')
    return result


def run_passed(row):
    """True, False, or None when acceptance or critical failure is unknown."""
    if row['accepted'] is False or row['critical_failure'] is True:
        return False
    return True if row['accepted'] is True and row['critical_failure'] is False else None


def case_results(pairs, baseline, candidate):
    """Per case: a failure in every trial is not the same evidence as one bad run."""
    cases = defaultdict(list)
    for pair in pairs:
        cases[pair[baseline]['case_id']].append(pair)
    results = []
    for case_id, trials in sorted(cases.items()):
        outcomes = {arm: [run_passed(pair[arm]) for pair in trials] for arm in (baseline, candidate)}
        runs = {arm: 'UNKNOWN' if None in values else
                     'MIXED' if len(set(values)) == 2 else
                     ('SINGLE_' if len(values) == 1 else 'ALL_') + ('PASSED' if values[0] else 'FAILED')
                for arm, values in outcomes.items()}
        change = None if 'UNKNOWN' in runs.values() else sum(outcomes[candidate]) - sum(outcomes[baseline])
        results.append({'case_id': case_id, 'trials': len(trials), 'runs': runs,
                        'effect': 'UNKNOWN' if change is None else
                                  'HELPED' if change > 0 else 'HURT' if change < 0 else 'NO_OBSERVED_EFFECT'})
    return results


def stage_evidence(pairs, arm):
    counts = {stage: defaultdict(int) for stage in STAGES}
    for pair in pairs:
        for stage in STAGES:
            counts[stage][pair[arm].get('stages', {}).get(stage, 'UNKNOWN')] += 1
    return {'stages': counts, 'skill_loaded_in_all_runs': set(counts['skill_loaded']) == {'PASS'}}


def compare(records, baseline, candidate, family=None, cases=None, cases_sha256=None):
    require(nonblank(baseline) and nonblank(candidate) and baseline != candidate, 'arms must differ')
    validate_records(records)
    filtered = [r for r in records if family is None or r['task_family'] == family]
    require(filtered, 'no matching task family')
    # The list has no family, so with --family it could not tell a planned run from an unplanned one.
    require(cases is None or len(filtered) == len(records),
            'frozen cases cover one task family: give each family its own records file and list')
    families = {r['task_family'] for r in filtered}
    studies = {r['study_id'] for r in filtered}
    require(len(families) == 1, 'multiple task families: compare one family at a time')
    require(len(studies) == 1, 'multiple studies: compare one frozen study at a time')
    pairs = defaultdict(dict)
    for row in filtered:
        require(row['arm'] in (baseline, candidate), 'unexpected arm: ' + row['arm'])
        key = (row['study_id'], row['task_family'], row['case_id'], row['trial_id'])
        require(row['arm'] not in pairs[key], f'duplicate arm for {key}')
        pairs[key][row['arm']] = row
    require(all(set(rows) == {baseline, candidate} for rows in pairs.values()),
            'unpaired task: exactly one record per arm is required')
    # A repeated trial is not a new held-out task. Check stable case/group/input IDs.
    identity_splits = defaultdict(set)
    case_conditions = defaultdict(set)
    for row in filtered:
        identities = [('case', row['case_id'])]
        group = row.get('case_group_id')
        if group is not None:
            require(nonblank(group), 'invalid case_group_id')
            identities.append(('group', group))
        fingerprint = row.get('input_sha256')
        if fingerprint is not None:
            require(type(fingerprint) is str and len(fingerprint) == 64
                    and all(c in '0123456789abcdef' for c in fingerprint), 'invalid input_sha256')
            identities.append(('input', fingerprint))
        for identity in identities:
            identity_splits[identity].add(row['split'])
        case_conditions[row['case_id']].add((row['acceptance_id'], group, fingerprint))
    require(all(len(splits) == 1 for splits in identity_splits.values()),
            'calibration/holdout leakage: a case, group or identical input crosses splits')
    require(all(len(conditions) == 1 for conditions in case_conditions.values()),
            'non-matched repeated case identity or acceptance')
    mismatched = []
    for key, pair in pairs.items():
        a, b = pair[baseline], pair[candidate]
        for property_name in ('split', 'environment_id', 'acceptance_id', 'data_kind', 'case_group_id', 'input_sha256'):
            if a.get(property_name) != b.get(property_name):
                mismatched.append((key, property_name))
    require(not mismatched, 'non-matched conditions: ' + str(mismatched[:3]))
    # Do not aggregate results across hosts/configurations as though they were a single calibration context.
    environments = {pair[baseline]['environment_id'] for pair in pairs.values()}
    require(len(environments) == 1, 'multiple environments: evaluate each host/configuration separately')
    rows = [pairs[key] for key in sorted(pairs)]
    kinds = sorted({pair[baseline]['data_kind'] for pair in rows})
    require(len(kinds) == 1, 'mixed synthetic and observed study')
    # Without a frozen list, a case nobody ran leaves no trace here. Say so rather than imply coverage.
    not_run = []
    coverage = {'status': 'UNVERIFIED_NO_FROZEN_CASES', 'planned_pairs': None,
                'recorded_pairs': len(rows), 'not_run': None, 'cases_sha256': None}
    if cases is not None:
        planned = planned_trials(cases, next(iter(studies)))
        for pair in rows:
            row = pair[baseline]
            case = planned.get((row['case_id'], row['trial_id']))
            require(case is not None, f"unplanned run: {row['case_id']}/{row['trial_id']}")
            require(all(row[k] == case[k] for k in ('split', 'acceptance_id')),
                    f"run differs from the frozen case: {row['case_id']}")
        recorded = {(pair[baseline]['case_id'], pair[baseline]['trial_id']) for pair in rows}
        not_run = [{'case_id': c, 'trial_id': t, 'split': case['split']}
                   for (c, t), case in sorted(planned.items()) if (c, t) not in recorded]
        coverage = {'status': 'INCOMPLETE' if not_run else 'COMPLETE', 'planned_pairs': len(planned),
                    'recorded_pairs': len(rows), 'not_run': not_run, 'cases_sha256': cases_sha256}
    by_split = {}
    for split in ('calibration', 'holdout'):
        these = [pair for pair in rows if pair[baseline]['split'] == split]
        missing = any(item['split'] == split for item in not_run)
        if not these:
            if missing:
                by_split[split] = {'pairs': 0, 'quality_signal': 'INCOMPLETE_NOT_RUN'}
            continue
        qa = {arm: {'accepted': sum(r[arm]['accepted'] is True for r in these),
                    'rejected': sum(r[arm]['accepted'] is False for r in these),
                    'unknown': sum(r[arm]['accepted'] is None for r in these),
                    'critical_failures': sum(r[arm]['critical_failure'] is True for r in these),
                    'critical_unknown': sum(r[arm]['critical_failure'] is None for r in these)}
              for arm in (baseline, candidate)}
        complete_usage = all(pair[arm]['whole_task_metered'] and pair[arm]['total_tokens'] is not None
                             for pair in these for arm in (baseline, candidate))
        total_tokens = ({arm: sum(pair[arm]['total_tokens'] for pair in these)
                         for arm in (baseline, candidate)} if complete_usage else None)
        tokens_delta = (total_tokens[baseline] - total_tokens[candidate] if total_tokens else None)
        money_ok = all(pair[arm]['whole_task_metered'] and valid_number(pair[arm].get('total_money'))
                       and nonblank(pair[arm].get('currency'))
                       for pair in these for arm in (baseline, candidate))
        currencies = {pair[arm]['currency'] for pair in these for arm in (baseline, candidate)
                      if nonblank(pair[arm].get('currency'))}
        money_totals = ({arm: finite_sum(pair[arm]['total_money'] for pair in these)
                         for arm in (baseline, candidate)} if money_ok and len(currencies) == 1 else None)
        # Descriptive only: no statistical test or confidence assertion here.
        # Even equal failure rates are NOT acceptable output quality; a candidate must pass every observed case
        # for a clean descriptive pilot signal. This is not a statistical non-inferiority determination.
        known_quality = all(pair[arm]['accepted'] is not None and pair[arm]['critical_failure'] is not None
                            for pair in these for arm in (baseline, candidate))
        candidate_passed = all(pair[candidate]['accepted'] is True and pair[candidate]['critical_failure'] is False
                               for pair in these)
        quality_signal = ('UNKNOWN_OR_FAILURE' if not (known_quality and candidate_passed)
                          else 'INCOMPLETE_NOT_RUN' if missing else 'DESCRIPTIVE_CANDIDATE_PASSED')
        # Include failed attempts in the numerator; unknown outcomes are not zero failures.
        per_accepted = {}
        for arm in (baseline, candidate):
            arm_quality_known = all(pair[arm]['accepted'] is not None and
                                    pair[arm]['critical_failure'] is not None for pair in these)
            passed = sum(pair[arm]['accepted'] is True and pair[arm]['critical_failure'] is False
                         for pair in these)
            per_accepted[arm] = {
                'accepted_results': passed,
                'tokens': total_tokens[arm] / passed if total_tokens is not None and arm_quality_known and passed else None,
                'money': money_totals[arm] / passed if money_totals is not None and arm_quality_known and passed else None,
                'scope': 'All recorded task costs, including failures; descriptive, not equal-quality proof.'}
        configuration = {}
        for arm in (baseline, candidate):
            observed = [pair[arm] for pair in these]
            unknown = sum(any(r[k] is None or str(r[k]).strip().upper() in
                              ('UNKNOWN', 'UNVERIFIED', 'NOT_OBSERVED')
                              for k in ('model_observed', 'effort_observed')) for r in observed)
            different = sum(any(r[o] is not None and str(r[o]).strip().upper() not in
                                 ('UNKNOWN', 'UNVERIFIED', 'NOT_OBSERVED') and r[q] != r[o]
                                 for q, o in (('model_requested', 'model_observed'),
                                              ('effort_requested', 'effort_observed')))
                            for r in observed)
            configuration[arm] = {
                'status': 'REVIEW_REQUIRED' if different else 'UNVERIFIED' if unknown else 'DECLARED_MATCH',
                'unknown_rows': unknown, 'different_label_rows': different,
                'distinct_requested_configurations': len({(r['model_requested'], r['effort_requested']) for r in observed}),
                'note': 'Labels and receipts only; differences may be overrides or aliases. No runtime attestation.'}
        by_split[split] = {'pairs': len(these),
                           'unique_cases': len({pair[baseline]['case_id'] for pair in these}),
                           'unique_case_groups': len({pair[baseline].get('case_group_id') or pair[baseline]['case_id'] for pair in these}),
                           'input_identity': 'DECLARED_MATCH' if all(pair[arm].get('input_sha256') for pair in these for arm in (baseline, candidate)) else 'UNVERIFIED',
                           'configuration_attribution': configuration,
                           'changed_configuration': [k for k in ('model_requested', 'effort_requested')
                                                     if any(pair[baseline][k] != pair[candidate][k] for pair in these)],
                           'case_results': case_results(these, baseline, candidate),
                           'stage_evidence': {arm: stage_evidence(these, arm) for arm in (baseline, candidate)},
                           'cost_per_accepted_result': per_accepted,
                           'quality': qa, 'quality_signal': quality_signal,
                           'total_tokens': total_tokens, 'candidate_token_reduction': tokens_delta,
                           'total_money': money_totals, 'currency': next(iter(currencies)) if money_totals else None,
                           'money_comparable': money_totals is not None}
    return {
        'source_kind': kinds[0], 'study_ids': sorted({pair[baseline]['study_id'] for pair in rows}),
        'task_families': sorted({pair[baseline]['task_family'] for pair in rows}),
        'baseline': baseline, 'candidate': candidate, 'total_matched_pairs': len(rows),
        'coverage': coverage, 'split_results': by_split,
        'selection_evidence': 'NOT_CALIBRATED_BY_THIS_TOOL',
        'scope': 'Receipt format and descriptive paired totals only; source claims not authenticated, empirical quality not validated, statistical non-inferiority not established.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records', help='JSONL: one whole-task record for each case/arm')
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--candidate', required=True)
    parser.add_argument('--family', default=None)
    parser.add_argument('--cases', help='JSON case list frozen before the runs; planned pairs without records become NOT_RUN')
    args = parser.parse_args()
    try:
        cases, digest = load_cases(args.cases) if args.cases else (None, None)
        result = compare(load_records(args.records), args.baseline, args.candidate, args.family, cases, digest)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'status': 'FAIL', 'reason': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
