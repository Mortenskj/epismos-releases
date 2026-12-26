#!/usr/bin/env python3
"""loopMOS SETUP plan calculator (not a model executor).

Produces a frozen, inspectable loop layout. It neither invokes plugins nor
performs a test, and its output is planning evidence only.
"""
from __future__ import annotations
import argparse
import json
import importlib.util
import math
import sys
from pathlib import Path


def interval_for(n: int, cadence: str = 'ADAPTIVE', fixed_k: int = 5) -> int:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError('N must be a positive integer')
    if not isinstance(fixed_k, int) or isinstance(fixed_k, bool) or fixed_k < 2:
        raise ValueError('K must be an integer >= 2')
    if cadence == 'FIXED':
        return fixed_k
    if cadence != 'ADAPTIVE':
        raise ValueError('CADENCE must be ADAPTIVE or FIXED')
    # Resource-management heuristic, not evidence of optimal cadence.
    if n < 5:
        return max(2, n)
    if n <= 30:
        return 5
    if n <= 100:
        return 10
    if n <= 250:
        return 20
    return 25


def build_plan(n: int, mode: str = 'RESEARCH', cadence: str = 'ADAPTIVE', k: int = 5, stop_mode: str = 'EXACT_N', resource_config=None) -> dict:
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 10000:
        raise ValueError('N must be an integer from 1 to 10000')
    if mode not in ('RESEARCH', 'BENCHMARK'):
        raise ValueError('MODE must be RESEARCH or BENCHMARK')
    if stop_mode not in ('EXACT_N', 'GOAL_BOUNDED'):
        raise ValueError('STOP_MODE must be EXACT_N or GOAL_BOUNDED')
    eff = interval_for(n, cadence, k)
    slots = []
    for i in range(1, n + 1):
        checkpoint = i % eff == 0
        next_after_checkpoint = i > 1 and (i - 1) % eff == 0
        paired = mode == 'BENCHMARK'
        slots.append({
            'i': i,
            'kind': 'A_B_PAIR' if paired else 'WORK',
            'checkpoint_after': checkpoint,
            'ab_prologue': bool(next_after_checkpoint and not paired),
            'feedback_from': (i - 1 if i > 1 else None),
            'ledger_segment': math.ceil(i / 20),
        })
    checkpoints = [a['i'] for a in slots if a['checkpoint_after']]
    prologues = [a['i'] for a in slots if a['ab_prologue']]
    plan = {
        'protocol': 'loopMOS.SETUP.v1',
        'mode': mode,
        'requested_loops': n,
        'cadence': {'policy': cadence, 'interval': eff, 'basis': 'HEURISTIC'},
        'counts': {
            'full_work_loops': n,
            'checkpoint_overlays': len(checkpoints),
            'ab_prologues': len(prologues),
            'paired_ab_loops': n if paired else 0,
            'ledger_segments': math.ceil(n / 20),
        },
        'checkpoint_positions': checkpoints,
        'ab_prologue_positions': prologues,
        'final_synthesis': 'AFTER_N_OUTSIDE_LOOP_BUDGET',
        'schedule': slots,
        'status': 'PLAN_ONLY_NOT_EXECUTED',
    }
    if stop_mode == 'GOAL_BOUNDED':
        # All positions are potential maxima, not guaranteed executed rounds.
        # Real criterion/oracle definitions belong to the frozen RUN config.
        plan['stop_mode'] = 'GOAL_BOUNDED'
        plan['maximum_loops'] = n
        plan['early_exit'] = 'ALL_PREDECLARED_ORACLES_PASS'
        plan['possible_terminal_statuses'] = ['GOAL_REACHED', 'BUDGET_EXHAUSTED', 'BLOCKED']
        plan['counts']['potential_full_work_loops'] = n
        plan['schedule_is_upper_bound'] = True
        plan['mechanical_controller'] = 'loop-goal/scripts/goal_control.py'
    if resource_config is not None:
        path = Path(__file__).resolve().parents[2] / 'loop-executor/scripts/run_context.py'
        spec = importlib.util.spec_from_file_location('setup_context', path)
        context = importlib.util.module_from_spec(spec); spec.loader.exec_module(context)
        plan['resource_budget'] = context.check_budget(resource_config['limits'], n, resource_config.get('plan'))
    return plan


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):  # a Windows console code page cannot carry every character
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n', type=int, required=True)
    parser.add_argument('--mode', choices=['RESEARCH', 'BENCHMARK'], default='RESEARCH')
    parser.add_argument('--cadence', choices=['ADAPTIVE', 'FIXED'], default='ADAPTIVE')
    parser.add_argument('--k', type=int, default=5)
    parser.add_argument('--stop-mode', choices=['EXACT_N', 'GOAL_BOUNDED'], default='EXACT_N')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--resource-config', type=Path, help='Declared caps and optional all-arm/repetition plan; creates no run')
    args = parser.parse_args()
    try:
        resources = json.loads(args.resource_config.read_bytes()) if args.resource_config else None
        result = build_plan(args.n, args.mode, args.cadence, args.k, args.stop_mode, resources)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    data = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data, encoding='utf-8')
    else:
        print(data, end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
