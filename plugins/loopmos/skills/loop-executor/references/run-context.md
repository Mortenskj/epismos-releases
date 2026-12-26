# Intent, continuity and resource contract (v0.6.8)

## Contents
- Recover intent and choose work
- Freeze and budget a local run
- Run, interrupt and resume
- Evidence and acceptance
- Scope and limits

## Recover intent and choose work

Read the original task, owner corrections and deciding sources. Keep one compact
Intent Lock: objective and why; hard constraints/non-goals; accepted decisions;
source references; baseline; acceptance checks; remaining work; authority and
resource boundaries. Distinguish owner decisions from assistant suggestions or
unverified completion claims. A status question does not replace the objective;
an explicit correction/pause/cancellation does govern the next action.

Reuse accepted behavior and an adequate operating brief. Do not manufacture a
feature or benchmark to keep working after the agreed task is complete. Compile
one short task-specific brief when useful; do not recursively generate prompts.
Use Full UBMA at a material decision or explicit cadence, lighter focused checks
otherwise. Preserve the owner's canonical UBMA specification. Existing explicit
EXACT_N and opt-in GOAL_BOUNDED rules still control counting and stopping. No new
default six-loop policy overrides them; SETUP always runs zero work loops.

## Freeze and budget a local run

For a new run on a Python/file surface, put `context_required: true` in the
EXACT_N brief or GOAL_BOUNDED config before controller init. Then initialize
`scripts/run_context.py` against the actual state file, before starting work.
Both controllers reject freeze/record if required context or an accounted start
is missing. Existing old runs can remain legacy; never retroactively certify
their unobserved consumption. Do not overwrite or reinitialize a run to resume.

`context-config.json` has `intent`, `limits`, `sources`, and optional `plan`:

```json
{
  "intent": {
    "objective": "Output READY",
    "why": "Deliver a usable formatter",
    "original_task": "Repair the formatter",
    "authority": "Local work only",
    "constraints": ["Keep original source"],
    "non_goals": ["No publication"],
    "accepted_decisions": ["READY is the acceptance target"]
  },
  "limits": {"loop_starts": 2, "tool_calls": 8, "model_calls": 0, "helper_starts": 0},
  "sources": ["original-task.md"],
  "plan": {"cases": 2, "arms": 1, "repetitions": 1,
           "model_calls_per_unit": 0, "helper_starts": 0, "tool_calls": 8}
}
```

Objective/constraints must equal the owning controller's frozen values.
Copy necessary nonsecret deciding sources inside the run directory; paths and
actual bytes are hashed. Preserve the original task, not just a summary.
Remote facts still require current retrieval when material; a copied file or
hash does not prove freshness or truth. Changed owner decisions require an
explicitly related new run/brief, retaining prior failures and consumption.

Declare all-in cases x arms x repetitions x model calls per unit, plus total
tools/helpers. `setup_plan.py --resource-config FILE` checks this arithmetic and
caps without starting a run. Failed/cancelled/unknown-outcome starts, retries,
context transfer and synthesis belong in the total estimate. Estimates remain
HEURISTIC unless measured. No cap/telemetry means UNKNOWN, not zero consumption.
`loop_starts` is required; optional caps are `tool_calls`, `model_calls`,
`helper_starts`, `tokens`, `elapsed_seconds` and `weekly_percent`, in nonnegative integer units.
With `weekly_percent` (1..100), each `start` needs `--weekly-percent <reading>`, read from the
host just before; at or above the cap the loop does not start. The helper cannot read the figure
itself, and usage inside a started loop is not stopped. Without a reading, stop and say so.
Elapsed time uses the original persisted wall clock and includes downtime.
Status and resume recompute the same remaining time and refuse to recommend
new/unfrozen work after expiry. Capsules retain the stable ledger projection;
the passage of time alone does not make a capsule stale. A pending frozen
candidate may still have its existing evidence recorded; this does not permit
new work or additional external calls beyond the frozen resource limits.

## Run, interrupt and resume

Use the actual owning controller for init/freeze/evaluate/record as before.
For context-managed runs, call the context helper **before executing work**:

```text
python skills/loop-executor/scripts/run_context.py init --state RUN/state.json --config RUN/context-config.json
python skills/loop-executor/scripts/run_context.py start --state RUN/state.json --reason "Execute iteration 1"
python skills/loop-executor/scripts/run_context.py charge --state RUN/state.json --kind tool_calls --amount 1 --reason "Reserve next test call"
# Produce candidate, freeze with the owning controller, actually test, record.
python skills/loop-executor/scripts/run_context.py capsule --state RUN/state.json --capsule RUN/capsule.json
python skills/loop-executor/scripts/run_context.py resume --state RUN/state.json --capsule RUN/capsule.json
```

For goal mode, `--state RUN/goal-ledger.json` addresses the goal controller.
Reserve each capped external resource before its use; no refunds for failed or
unknown outcomes. A start before interruption remains spent. Resume that same
active iteration without starting/counting it again. Pre-freeze work may be
abandoned with a reason; its start remains spent. Never abandon a frozen
candidate to hide its result: evaluate it, record the real block, or retain the
pending state. Do not edit a frozen candidate to repair it; use the next loop.

The capsule contains Intent Lock, source hashes, controller binding, started vs
closed/executed loops, previous feedback and digest, remaining declared budget,
pending work and exact next action. Resume revalidates controller artifacts and
evidence, source bytes, context, journal and the complete capsule snapshot.
Stale/missing/tampered material blocks dependent execution. Rebuild a stale
capsule only from the verified actual ledger, never by copying its old counts.
For EXACT_N, an unreferenced canonical receipt also blocks resume: the ledger
may have rolled back or interrupted a record write. Preserve both versions and
reconcile the evidence explicitly; do not delete the later receipt or rerun work
to hide the inconsistency.

When there is exactly one current pending receipt, use the explicit recovery
operation on the EXACT_N controller, inside existing local task authority:

```text
python skills/loop-executor/scripts/loop_control.py recover RUN/state.json --iteration 2
```

It also closes an iteration whose `NOT_RUN` receipt was written before an interruption;
`status` then shows `recoverable_iteration`. For an EXECUTED receipt this checks the run ID, pending artifact/descriptor, feedback digest, complete
criterion/evidence references, chronology, source-bound context and existing
start accounting before atomically attaching the already-written receipt.
It does not run an oracle, start a loop, refund usage, or alter receipt bytes.
Retrying the same recovered iteration returns ALREADY_RECORDED without writes.
After successful recovery, generate a new capsule from actual state; the old
pre-closure capsule is stale. This is an explicit validated repair, not universal
automatic crash recovery. Older orphan receipts without the run ID added in
0.6.1, ambiguous receipts, missing evidence or changed sources remain BLOCKED;
preserve them for explicit reconciliation instead of guessing.
Completing a pending record at a spent start cap is allowed; new starts are not.
When terminal, next action is NONE. Extra owner-requested work is a distinct run.

## Evidence and acceptance

Keep source inspection, locally executed tests, actual host routing, provider
configuration and human acceptance separate. SOURCE_LOADED is not native plugin
activation; hashes prove local byte integrity, not honest measurement. The
helper reports `LOCAL_LEDGER_AND_DECLARED_RESOURCES_ONLY`. External tests still
must actually run. A resource declaration is not universal host telemetry.

For A/B work freeze the hypothesis, changed factor, matched inputs/tool access,
model/effort where observed, rubric, budget and threshold. Preserve raw results,
use untouched holdouts where feasible, and report compromised isolation. A
single fixture or paired screening run is not general efficacy evidence.
Do not call ordinary model critique an independent oracle.

## Scope and limits

One context manages one controller ledger, with one writer. EXACT_N retains its
20-loop segment limit. For multi-segment/multi-run tasks, retain one outer task
budget and include earlier usage; separate child contexts do not mechanically
prove an aggregate task cap. Without an adequate outer accountant, label that
aggregate PROTOCOL_ONLY and do not claim global enforcement.

Context is tamper-evident against accidental/stale changes, not authenticated
against an actor rewriting all files/hashes. Controllers do not execute tests,
meter external tokens, switch models, create agents, or continue in the
background. Resource start/charge is operator-declared; bypassing all controls
cannot be ruled out by a skill. Optional uncapped dimensions remain unknown.

Without Python/files, follow the same Intent Lock, start accounting and capsule
protocol in the current context and label it PROTOCOL_ONLY. Carry original task
and accessible evidence into the next chat; no promise of invisible memory.
