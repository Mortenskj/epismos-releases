#!/usr/bin/env python3
"""SETUP precedence shim for the existing loopMOS lifecycle hook.

This shim delegates all regular hook events unchanged to loop_hooks.py.
Explicit SETUP requests are routed through its normal submit-retirement path,
with the numerical loop directive sanitized out to prevent a false run ticket.
The original hook and controller remain unmodified.
"""
from __future__ import annotations
import json
import re
import sys

# Start-of-message, owner-level instruction only; do not interpret an arbitrary
# quote/reference deep inside pasted data as a setup request.
_SETUP = re.compile(
    r"^\s*(?:/\s*)?(?:@)?loopmos\s*(?:[:\-]\s*)?"
    r"(?:setup\b|lav\s+(?:et\s+(?:\w+\s+){0,2})?setup\b|plan(?:læg|laeg)\b)", re.I
)
_SETUP_ALTERNATE = re.compile(
    r"^\s*(?:lav\s+et\s+setup|planlæg\s+et\s+setup)\s+"
    r"(?:med\s+)?(?:@)?loopmos\b", re.I
)


# A goal cap is not a legacy EXACT_N ticket. Keep the original STOP hook
# attached for existing runs, but prevent a false fixed-budget ticket.
_GOAL = re.compile(
    r"^\s*(?:/\s*)?(?:@)?loopmos\s*(?:[:\-]\s*)?"
    r"(?:goal\b|målstyret\b|maalstyret\b|goal[_\- ]bounded\b)", re.I
)


_GOAL_BOUNDED_IMPERATIVE = re.compile(
    r"^\s*(?:kør|run|iterate)\b(?=.{0,160}\b(?:indtil|until|stop\s+when|stop\s+når)\b)"
    r"(?=.{0,160}\b(?:max(?:imum)?|maks(?:imalt)?|højst|up\s+to)\b)", re.I | re.S
)
_GOAL_PREFIX_STOP = re.compile(
    r"^\s*(?:/\s*)?(?:@)?loopmos\s*[:\-]\s*"
    r"(?:run|kør)\b(?=.{0,160}\b(?:indtil|until|stop\s+when|stop\s+når)\b)", re.I | re.S
)


def is_goal_intent(prompt: str) -> bool:
    return bool(_GOAL.search(prompt) or _GOAL_BOUNDED_IMPERATIVE.search(prompt)
                or _GOAL_PREFIX_STOP.search(prompt))


def is_setup_intent(prompt: str) -> bool:
    return bool(_SETUP.search(prompt) or _SETUP_ALTERNATE.search(prompt))


def main() -> int:
    try:
        sys.stdin.reconfigure(encoding='utf-8')
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
    try:
        payload = json.load(sys.stdin)
        event = payload.get('hook_event_name')
        import loop_hooks as legacy
        if event == 'UserPromptSubmit':
            if is_setup_intent(payload.get('prompt') or '') or is_goal_intent(payload.get('prompt') or ''):
                # This only changes the private hook-parser input, NOT the user
                # prompt ChatGPT sees. Retire prior ticket as usual, start none.
                payload = {**payload, 'prompt': 'loopMOS SETUP/GOAL — not a legacy EXACT_N directive'}
            result = legacy.handle_submit(payload)
        elif event == 'Stop':
            result = legacy.handle_stop(payload)
        elif event == 'Interrupt':
            result = legacy.handle_interrupt(payload)
        else:
            result = None
        if result is not None:
            print(json.dumps(result, ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({'systemMessage': f'loopMOS setup guard error: {type(exc).__name__}'}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
