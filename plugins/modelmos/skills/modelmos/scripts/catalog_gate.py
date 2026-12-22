#!/usr/bin/env python3
"""Offline Codex model/list compatibility gate. No model calls or setting changes.

A supplied catalog cannot prove current runtime, entitlement, provenance or savings.
Input: one saved model/list result or JSON-RPC response. No history/config scanning.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def text(value: object) -> bool:
    if type(value) is not str or not value.strip() or len(value) > 256:
        return False
    if any(ord(c) < 32 or 127 <= ord(c) < 160 for c in value):
        return False
    try:
        value.encode('utf-8', errors='strict')
    except UnicodeError:
        return False
    return True


def unique(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def load(path: str) -> dict:
    with Path(path).open('rb') as f:
        raw = f.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, 'catalog exceeds 2 MiB limit')
    return json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('non-finite JSON value')))


def check(payload: dict, model: str, effort: str | None = None, *,
          allow_hidden: bool = False, first_page: bool = False) -> dict:
    require(text(model), 'model must be a nonempty identifier')
    require(effort is None or text(effort), 'effort must be a string or omitted')
    require(type(allow_hidden) is bool, 'allow_hidden must be boolean')
    require(type(first_page) is bool, 'first_page must be boolean')
    require(type(payload) is dict, 'catalog must be an object')
    require('error' not in payload, 'RPC error is not a model catalog')
    data = payload.get('result', payload)
    require(type(data) is dict and type(data.get('data')) is list, 'expected model/list data array')
    require(len(data['data']) <= 2000, 'too many catalog entries')
    cursor = data.get('nextCursor', 'MISSING')
    require(cursor is None or text(cursor), 'nextCursor must be string or null')
    complete = first_page and cursor is None
    matches = []
    for row in data['data']:
        require(type(row) is dict and text(row.get('model')), 'invalid model entry')
        require('id' not in row or text(row['id']), 'invalid catalog id')
        require(type(row.get('hidden', False)) is bool, 'hidden must be boolean')
        if model == row['model'] or model == row.get('id'):
            matches.append(row)
    result = {'status': None, 'catalog_complete': complete, 'model': model,
              'effort': effort, 'effort_source': 'REQUESTED' if effort is not None else 'UNRESOLVED',
              'scope': 'SUPPLIED_CATALOG_COMPATIBILITY_ONLY', 'current_model': 'UNKNOWN',
              'current_effort': 'UNKNOWN', 'entitlement': 'UNVERIFIED',
              'provenance': 'UNVERIFIED', 'execution': 'NOT_RUN', 'optimality': 'UNVERIFIED'}
    if not matches:
        if cursor is not None:
            result['status'] = 'NEEDS_MORE_PAGES'
        elif complete:
            result['status'] = 'NOT_LISTED'
        else:
            result['status'] = 'PAGE_COVERAGE_UNVERIFIED'
        return result
    if len(matches) != 1:
        result['status'] = 'AMBIGUOUS_MODEL'
        return result
    row = matches[0]
    result['model'] = row['model']
    if row.get('hidden', False) and not allow_hidden:
        result['status'] = 'HIDDEN_MODEL_REVIEW'
        return result
    efforts = row.get('supportedReasoningEfforts')
    if efforts is None:
        result['status'] = 'EFFORT_UNRESOLVED'
        return result
    require(type(efforts) is list, 'invalid supportedReasoningEfforts')
    names = []
    for entry in efforts:
        require(type(entry) is dict and text(entry.get('reasoningEffort')), 'invalid effort entry')
        names.append(entry['reasoningEffort'])
    require(len(names) == len(set(names)), 'duplicate effort entry')
    chosen = effort
    if chosen is None:
        chosen = row.get('defaultReasoningEffort')
        if chosen is None:
            result['status'] = 'EFFORT_UNRESOLVED'
            return result
        require(text(chosen), 'invalid default effort')
        result['effort_source'] = 'CATALOG_DEFAULT_NOT_OPTIMALITY'
        result['effort'] = chosen
    result['status'] = 'SUPPORTED_IN_CATALOG' if chosen in names else 'UNSUPPORTED_EFFORT'
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog')
    parser.add_argument('--model', required=True)
    parser.add_argument('--effort')
    parser.add_argument('--allow-hidden', action='store_true')
    parser.add_argument('--first-page', action='store_true',
                        help='The saved response came from a request with no pagination cursor.')
    args = parser.parse_args()
    try:
        result = check(load(args.catalog), args.model, args.effort, allow_hidden=args.allow_hidden,
                       first_page=args.first_page)
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(json.dumps({'status': 'INVALID_INPUT', 'reason': str(exc), 'execution': 'NOT_RUN'}, ensure_ascii=True), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2))
    return 0 if result['status'] == 'SUPPORTED_IN_CATALOG' else 1


if __name__ == '__main__':
    sys.exit(main())
