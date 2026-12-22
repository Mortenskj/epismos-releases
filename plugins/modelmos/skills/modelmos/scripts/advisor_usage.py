#!/usr/bin/env python3
"""Strict offline accounting of final Anthropic Messages responses with Advisor.

No network, worker launch, pricing, evidence authentication or whole-task acceptance.
Input is a nonempty JSON array of final response objects, never streaming deltas.
"""
from __future__ import annotations
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

COUNTERS = ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')
MAX_BYTES = 8 * 1024 * 1024
MAX_INT = 2**63 - 1


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def label(value: object) -> bool:
    if not (type(value) is str and 0 < len(value) <= 512 and bool(value.strip())
            and not any(ord(c) < 32 or 127 <= ord(c) < 160 for c in value)):
        return False
    try:
        value.encode('utf-8', errors='strict')
    except UnicodeError:
        return False
    return True


def counters(obj: dict, where: str) -> dict:
    require(type(obj) is dict, f'{where}: expected an object')
    out = {}
    for key in COUNTERS:
        value = obj.get(key)
        require(type(value) is int and 0 <= value <= MAX_INT,
                f'{where}: missing or invalid {key}')
        out[key] = value
    return out


def total(values) -> int:
    out = sum(values)
    require(out <= MAX_INT, 'aggregate token count exceeds local sanity bound')
    return out


def normalize(responses: list) -> dict:
    require(type(responses) is list and 0 < len(responses) <= 10000,
            'expected 1..10000 final Messages responses')
    seen = set()
    starts, results = set(), set()
    errors, truncated, pauses = set(), set(), []
    sequence_issues = set()
    per_model = defaultdict(lambda: {**dict.fromkeys(COUNTERS, 0), 'iterations': 0})
    advisor_iterations = 0
    for index, response in enumerate(responses):
        require(type(response) is dict and response.get('type') == 'message',
                'expected final message objects, not events or API errors')
        rid, executor = response.get('id'), response.get('model')
        require(label(rid) and label(executor), 'response ID and model are required')
        require(rid not in seen, 'duplicate response ID; do not count cumulative snapshots twice')
        seen.add(rid)
        usage = response.get('usage')
        top = counters(usage, f'response {index}')
        iterations = usage.get('iterations')
        require(type(iterations) is list and 0 < len(iterations) <= 10000,
                'usage.iterations required; advisor usage cannot be inferred as zero')
        executor_totals = dict.fromkeys(COUNTERS, 0)
        for j, iteration in enumerate(iterations):
            require(type(iteration) is dict, 'iteration must be an object')
            kind = iteration.get('type')
            require(kind in ('message', 'advisor_message'), 'unknown iteration type')
            counts = counters(iteration, f'iteration {j}')
            if kind == 'message':
                require(iteration.get('model', executor) == executor, 'executor model mismatch')
                model = executor
                for k in COUNTERS:
                    executor_totals[k] = total((executor_totals[k], counts[k]))
            else:
                model = iteration.get('model')
                require(label(model), 'advisor iteration model is required')
                advisor_iterations += 1
            for k in COUNTERS:
                per_model[model][k] = total((per_model[model][k], counts[k]))
            per_model[model]['iterations'] += 1
        require(executor_totals == top, 'top-level/executor iterations mismatch')
        blocks = response.get('content')
        require(type(blocks) is list and len(blocks) <= 10000, 'content must be a list')
        for block in blocks:
            require(type(block) is dict, 'content block must be an object')
            if block.get('type') == 'server_tool_use' and block.get('name') == 'advisor':
                call = block.get('id')
                require(label(call), 'advisor call ID required')
                if call in starts:
                    sequence_issues.add("REPEATED_ADVISOR_START")
                starts.add(call)
            elif block.get('type') == 'advisor_tool_result':
                call, data = block.get('tool_use_id'), block.get('content')
                require(label(call) and type(data) is dict, 'invalid advisor result')
                variant = data.get('type')
                require(variant in ('advisor_result', 'advisor_redacted_result', 'advisor_tool_result_error'),
                        'unknown advisor result variant')
                if call in results:
                    sequence_issues.add("REPEATED_ADVISOR_RESULT")
                if call not in starts:
                    sequence_issues.add("ADVISOR_RESULT_BEFORE_START")
                if variant == 'advisor_result':
                    require(type(data.get('text')) is str, 'plaintext advisor payload required')
                elif variant == 'advisor_redacted_result':
                    require(type(data.get('encrypted_content')) is str and bool(data['encrypted_content']),
                            'encrypted advisor payload required')
                results.add(call)
                if variant == 'advisor_tool_result_error':
                    require(label(data.get('error_code')), 'error code required')
                    errors.add(call)
                elif data.get('stop_reason') == 'max_tokens':
                    truncated.add(call)
                # Advice and encrypted blobs are deliberately never evaluated or emitted.
        reason = response.get('stop_reason')
        require(label(reason), 'final stop_reason required')
        if reason == 'pause_turn':
            pauses.append(rid)
    pending = starts - results
    orphan = results - starts
    limitations = sorted(sequence_issues)
    if pending:
        limitations.append('PENDING_ADVISOR')
    if orphan:
        limitations.append('RESULT_WITHOUT_START_IN_SUPPLIED_RESPONSES')
    if errors:
        limitations.append('ADVISOR_ERROR')
    if truncated:
        limitations.append('ADVISOR_OUTPUT_TRUNCATED')
    if advisor_iterations != len(results - errors):
        limitations.append('ADVISOR_EVENT_USAGE_COUNT_DIFFERENCE')
    if responses[-1]['stop_reason'] != 'end_turn':
        limitations.append('LAST_RESPONSE_NOT_END_TURN')
    aggregate = {k: total(v[k] for v in per_model.values()) for k in COUNTERS}
    for value in per_model.values():
        value['reported_total_tokens'] = total(value[k] for k in COUNTERS)
    return {
        'status': 'REPORTED_RESPONSE_TOTALS',
        'response_count': len(responses),
        'reported_total_tokens': total(aggregate.values()),
        'token_categories': aggregate,
        'per_model': dict(sorted(per_model.items())),
        'advisor_usage_iterations': advisor_iterations,
        'advisor_call_ids': sorted(starts),
        'pending_advisor_ids': sorted(pending),
        'paused_response_ids': pauses,
        'limitations': limitations,
        'sequence_state': 'REVIEW_REQUIRED' if limitations else 'NO_EVENT_GAP_DETECTED',
        'whole_task_metered': False,
        'task_accepted': 'UNVERIFIED',
        'selection_evidence': 'NOT_CALIBRATED_BY_THIS_TOOL',
        'money': None,
        'savings': 'UNVERIFIED',
        'provenance': 'SUPPLIED_RESPONSES_NOT_AUTHENTICATED',
        'scope': 'Reported final-response counters only; excludes any omitted or unreturned requests and work outside this input. Cached input is counted once; output already includes thinking. Not a hard budget or a native execution test.',
    }


def unique(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def load(path: str) -> list:
    with Path(path).open('rb') as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, 'response file exceeds 8 MiB limit')
    def reject_constant(value):
        raise ValueError('non-finite JSON constant')
    return json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique,
                      parse_constant=reject_constant)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('responses', help='UTF-8 JSON array of complete final Messages responses')
    args = parser.parse_args()
    try:
        result = normalize(load(args.responses))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2))
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        print(json.dumps({'status': 'INVALID_OR_INCOMPLETE_INPUT', 'reason': str(exc),
                          'whole_task_metered': False, 'execution': 'NOT_RUN'}, ensure_ascii=True), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
