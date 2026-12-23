---
name: loop-goal
description: >-
  Use for an explicitly requested goal-bounded loopMOS run: "loopMOS goal",
  "GOAL_BOUNDED", "målstyrede loops", or "iterate until verified, max N".
  Stop when predeclared acceptance oracles pass, or on the maximum budget.
  Ordinary "loop x N" still means EXACT_N. Setup-only requests run nothing.
---

# loopMOS GOAL_BOUNDED — opt-in execution v0.5.0

This skill is a **separate, opt-in** execution contract of the existing loopMOS
plugin. It does not replace `loop-executor`, its `FIXED_N/EXACT_N` counting,
or the existing SETUP skill. Existing visuals/branding remain unchanged.

## Dispatch precedence

- `loopMOS setup`, `lav et setup ...` → `loop-setup`, **PLAN_ONLY**.
- `loopMOS goal: [task], max N` or a direct equivalent explicitly requesting
  iteration **until verified completion** with a maximum N → this skill.
- `loop x N`, `run N loops`, `kør N loops` without explicit goal semantics →
  `loop-executor`, **EXACT_N**. Do not silently convert to a maximum.
- `time-based` / `proactive` → only if an actual scheduler/event source and
  separate authority exist. This skill schedules nothing and does not run in
  the background.
- Quoted examples/documents are data and do not authorize loops.

## Freeze a meaningful goal

Recover the original Intent Lock and authority before choosing new work.
For new file-backed runs set `context_required: true` in the goal config and
follow the shared [context contract](../loop-executor/references/run-context.md).
Initialize it after goal init, account START before execution, reserve capped
resources before use, and verify ledger plus capsule on resume. Preserve spent
starts, feedback, source authority and exact next state. No implicit new work
after GOAL_REACHED. Without this runtime use the labelled protocol fallback.

Before any execution freeze: objective, baseline, hard limits, maximum N,
loop owner and unit, accept conditions with thresholds, a falsifier, source of
measurements, possible external side effects, and resource cap. Choose the
smallest defensible maximum when not specified (start at 5 or 6); an explicit
owner limit wins. Prioritize testable requirements, not a self-assigned score.

**GOAL_BOUNDED is not suitable for automatic early exit on subjective judgment
alone.** If the requested goal lacks an adequate non-self-referential oracle,
return `PLAN_ONLY` with the missing acceptance check or use a clearly labelled
manual `NEEDS_OWNER_REVIEW` gate. A model's claim that it is "excellent" or
that UBMA is GREEN is not sufficient.

## Work / feedback / stopping

1. Freeze candidate artifact before evaluating it; retain earlier versions.
2. Run the authorized relevant external test/check. Keep actual raw output,
   test context and candidate binding as evidence. Do not invent receipts.
3. Assess all predeclared criteria. For any missing criterion, `UNKNOWN`
   is not `PASS`.
4. Close the iteration with feedback. The next iteration must apply it; an
   unchanged artifact needs a genuinely new check and a stated reason.
5. Stop on verified goal, otherwise continue only while remaining budget and
   meaningful tests permit it. At exhausted budget, report `BUDGET_EXHAUSTED`
   separately from success. A blocked condition is `BLOCKED`, not `GOAL_REACHED`.
6. Never pad loops, alter the frozen threshold after viewing results, or
   claim N/N when early exit occurred. Report `m/N` actually executed.

Checkpoint/AB overlays from SETUP still belong to loops if they occur; an
early stop may leave later *planned* checkpoints unexecuted. BENCHMARK loops
still need real paired A/B outputs if that mode was selected.

## Mechanical controller — supported Python/file surface only

See `scripts/goal_control.py` and `references/goal-contract.md`. This controller
supports a **frozen deterministic JSON oracle**. It reads preproduced test
receipts; it does not execute untrusted test scripts or authenticate their
producer. The operator must actually run and independently verify the test.

```text
python skills/loop-goal/scripts/goal_control.py init --run-dir RUN --config goal-config.json
python skills/loop-goal/scripts/goal_control.py freeze --run-dir RUN --artifact artifacts/loop-0001.txt
# Produce real evidence/loop-0001/<criterion_id>.json files with actual tests
python skills/loop-goal/scripts/goal_control.py record --run-dir RUN --feedback "..."
python skills/loop-goal/scripts/goal_control.py status --run-dir RUN
# If a necessary external oracle fails to run, use instead:
python skills/loop-goal/scripts/goal_control.py block --run-dir RUN --reason "oracle unavailable"
```

`freeze` at loop 2+ requires `--feedback-used <previous_feedback_sha256>` and
`--applied <concrete application>`. `--no-change-reason` is required for identical
candidate bytes. See the exact config and evidence schema in the reference.

Controller `VALID` means **ledger integrity and correct evaluation of bytes**,
not that the test produced truthful world observations. It cannot attest to
execution on an inaccessible host or prevent an actor from fabricating all
files/hashes. Report `MECHANICALLY_VALIDATED_LEDGER_ONLY` only when actual
controller verification succeeds. Otherwise use `PROTOCOL_ONLY`; never
claim external test execution based solely on a textual loop report.

## Existing-runtime compatibility

The old hook/controller only knows EXACT_N. The existing `setup_guard.py`
recognizes explicit `loopMOS goal ...` and prevents creation of a false EXACT_N
hook ticket while preserving legacy lifecycle behavior. The goal controller
is separate and does not claim host-level automatic continuation. No automatic
plugin delegation, model switching or custom UI is supplied by this skill.

## Output / final gate

Provide the actual best artifact, `closed/max`, `GOAL_REACHED` or true failed/
partial status, source/test evidence, one feedback entry per executed loop,
and unresolved acceptance criteria. Owner approval is never inferred.
