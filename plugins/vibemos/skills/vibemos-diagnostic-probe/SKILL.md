---
name: vibemos-diagnostic-probe
description: Diagnose ambiguous Crit n' Run runtime failures by adding the smallest temporary probes needed to locate the first incorrect observable state or transition. Use only when direct source inspection plus existing executable checks do not already establish the cause with sufficient evidence; do not use for ordinary clear bugfixes, product decisions, architecture decisions, or project governance.
---

# vibeMOS - Diagnostic Probe

Use this skill only for a bounded Crit n' Run bug whose cause remains materially uncertain after normal source inspection and existing checks.

## Gate

- Project instructions, YAGNI, canonical-source rules, scope, and permitted mutation are higher authority.
- Require an already-bounded bug/reproduction and at least two plausible causes, or one missing observable link between known cause and symptom.
- If current evidence already identifies the cause strongly enough to fix and verify directly, return `NO_PROBE_NEEDED` with that evidence. Do not add instrumentation.
- If the likely cause lies outside the approved boundary, return control to the governing workflow rather than expanding scope.

## Probe loop

1. State the observed symptom and expected behavior in executable terms.
2. Sketch only the shortest relevant state pipeline from input/event to symptom.
3. Name the competing hypotheses that matter to the next action.
4. Add the minimum temporary, reversible probes that discriminate between those hypotheses. Prefer boundary observations over broad logging.
5. Re-run the same reproduction without changing product behavior.
6. Find the earliest observation where actual state/transition diverges from expected state/transition.
7. If that point is still ambiguous, move or refine probes around that boundary and rerun; do not fan out instrumentation everywhere.
8. Once the first divergence and responsible owner are supported, apply the smallest in-boundary root-cause fix when the governing task authorizes a fix.
9. Re-run the original reproduction plus the narrowest relevant regression check.
10. Remove temporary probes unless the governing task explicitly keeps a diagnostic mode.
11. Report the first divergence, deciding evidence, fix location if authorized, executed checks, and remaining uncertainty; then stop.

## Crit n' Run probe palette

Choose only what fits the failing pipeline:

- **Collision / movement:** previous and proposed position, sweep segment, spatial-hash candidate IDs, intersection result, collision normal/response.
- **Fixed-step / input:** frame delta, accumulator, substep index, queued intent, intent consumption, resulting state per substep.
- **Events / procs:** emit count, listener count, registration/removal, handler identity, effect application count.
- **Persistence / derived state:** pre-save state, serialized value, sanitized load, derived-state rebuild, cache/revision inputs.
- **UI / renderer:** authoritative gameplay value and displayed/rendered value from the same update boundary.

Prefer compact structured logs, counters, temporary assertions, or visible Canvas overlays when they directly discriminate hypotheses. Do not use "log everything" as a default.

## Evidence discipline

- `EXECUTED / PASS`: the named check was actually run and passed.
- `EXECUTED / FAIL`: the named check was actually run and failed.
- `SOURCE-INSPECTED ONLY`: source supports the statement; runtime behavior was not exercised.
- `UNVERIFIED`: the relevant behavior was not sufficiently checked.

Do not call a hypothesis the root cause until the reproduction plus probe evidence rules out the materially competing explanations. Do not leave temporary diagnostic code behind by accident.
