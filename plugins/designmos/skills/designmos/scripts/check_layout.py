"""Read-only checks of declared axis-aligned room envelopes. Stdlib only.

Not a room reconstruction, collision engine, daylight calculation or approval.
Input source/certainty is declared by the caller, not verified by this script.
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path

def require(ok, message):
    if not ok:
        raise ValueError(message)

def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) and not any(0xD800 <= ord(c) <= 0xDFFF for c in value)

def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result

def finite(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False

def overlaps(a, b):
    # Bounds are x_min,y_min,z_min,x_max,y_max,z_max. Touching faces do not overlap.
    return all(max(a[i], b[i]) < min(a[i+3], b[i+3]) for i in range(3))

def bounds_ok(bounds, name):
    require(isinstance(bounds, list) and len(bounds) == 6 and all(finite(v) for v in bounds), 'Bounds need six finite numeric coordinates: ' + name)
    require(all(bounds[i] < bounds[i+3] for i in range(3)), 'Bounds must have positive extent: ' + name)

def supplied(item):
    # A size the user gave counts as given; it is still not independently verified.
    return item['certainty'] in ('measured', 'user-reported') and item['bounds'] is not None

def check(data):
    require(isinstance(data, dict), 'Input must be an object')
    require(type(data.get('schema_version')) is int and data['schema_version'] == 1, 'schema_version must be integer 1')
    require(data.get('units') == 'm', 'Use metres explicitly; no automatic conversion')
    require(nonempty(data.get('frame')), 'A shared coordinate frame is required')
    items = data.get('items')
    required = data.get('required_ids')
    pairs = data.get('non_overlap_pairs')
    require(isinstance(items, list), 'items must be an array')
    require(isinstance(required, list) and all(nonempty(x) for x in required), 'required_ids must be an array of IDs')
    require(len(required) == len(set(required)), 'Duplicate required ID')
    require(isinstance(pairs, list), 'non_overlap_pairs must be an array')
    room = data.get('room')
    if room is not None:
        bounds_ok(room, 'room')
    by_id = {}
    for item in items:
        require(isinstance(item, dict) and nonempty(item.get('id')), 'Each item needs an ID')
        key = item['id']
        require(key not in by_id, 'Duplicate item ID: ' + key)
        require(nonempty(item.get('source')), 'Each item needs an actual source locator: ' + key)
        require(item.get('certainty') in ('measured', 'user-reported', 'assumed', 'unknown'), 'Invalid certainty (use measured, user-reported, assumed or unknown): ' + key)
        require(type(item.get('may_cross_room', False)) is bool, 'may_cross_room must be true or false: ' + key)
        require('bounds' in item, 'Each item needs bounds or explicit null: ' + key)
        bounds = item['bounds']
        if bounds is not None:
            bounds_ok(bounds, key)
        require(bounds is not None or item['certainty'] not in ('measured', 'user-reported'), 'Measured or user-reported item needs bounds: ' + key)
        by_id[key] = item
    checks = []
    for key in required:
        checks.append({'check': 'required:' + key, 'status': 'PASS' if key in by_id else 'FAIL', 'detail': 'Presence in supplied data only'})
        if key in by_id and not supplied(by_id[key]):
            checks.append({'check': 'required_geometry:' + key, 'status': 'UNKNOWN', 'detail': 'A required object has unmeasured geometry, even if not in a selected pair'})
    if room is None:
        checks.append({'check': 'inside_room', 'status': 'UNKNOWN', 'detail': 'No room size supplied; items longer than the wall would go unnoticed'})
    for key, item in by_id.items() if room is not None else ():
        if item.get('may_cross_room') or item['bounds'] is None:
            continue
        b = item['bounds']
        # A hair of tolerance: 0.6 + 0.8 + ... in floating point is not a real overrun.
        over = max(max(room[i] - b[i], b[i+3] - room[i+3]) for i in range(3))
        inside = over <= 1e-6
        checks.append({'check': 'inside_room:' + key, 'status': ('PASS' if inside else 'FAIL') if supplied(item) else 'UNKNOWN', 'outside_by_m': 0 if inside else round(over, 4), 'detail': 'Declared envelope against the declared room'})
    seen = set()
    for pair in pairs:
        require(isinstance(pair, list) and len(pair) == 2 and all(nonempty(x) for x in pair) and pair[0] != pair[1], 'Each pair needs two distinct IDs')
        tag = tuple(sorted(pair))
        require(tag not in seen, 'Duplicate overlap pair')
        seen.add(tag)
        require(all(key in by_id for key in pair), 'Overlap pair references a missing ID')
        a, b = (by_id[key] for key in pair)
        measured = supplied(a) and supplied(b)
        hit = overlaps(a['bounds'], b['bounds']) if a['bounds'] is not None and b['bounds'] is not None else None
        checks.append({'check': 'disjoint:' + ':'.join(pair), 'status': ('FAIL' if hit else 'PASS') if measured else 'UNKNOWN', 'conditional_overlap': hit, 'detail': 'Declared axis-aligned envelopes; source measurements are not independently verified'})
    if not required or not pairs:
        checks.append({'check': 'coverage', 'status': 'UNKNOWN', 'detail': 'Declare required objects and at least one material non-overlap pair; empty coverage cannot pass'})
    status = 'FAIL' if any(c['status'] == 'FAIL' for c in checks) else 'UNKNOWN' if any(c['status'] == 'UNKNOWN' for c in checks) else 'PASS'
    return {'status': status, 'scope': 'DECLARED_ENVELOPES_ONLY', 'checks': checks, 'not_checked': ['Accuracy/completeness of input and source locators', 'Rotated or curved geometry and full swept motion', 'Unlisted constraints, clearances, usability, daylight or building compliance']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    try:
        require(args.input.stat().st_size <= 2 * 1024 * 1024, 'Input exceeds 2 MiB')
        data = json.loads(args.input.read_text(encoding='utf-8'), object_pairs_hook=unique_keys,
                          parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Nonfinite JSON number')))
        result = check(data)
    except (ValueError, TypeError, OSError, KeyError, RecursionError) as exc:
        result = {'status': 'INVALID', 'error': str(exc), 'scope': 'INPUT_VALIDATION'}
    print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
    return {'PASS': 0, 'FAIL': 1, 'INVALID': 2, 'UNKNOWN': 3}[result['status']]

if __name__ == '__main__':
    raise SystemExit(main())
