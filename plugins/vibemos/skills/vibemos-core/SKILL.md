---
name: vibemos-core
description: >-
  Apply the vibeMOS operating discipline to implementation work in software projects that explicitly use vibeMOS. Use when the user explicitly asks to use vibeMOS, project instructions explicitly declare vibeMOS, or the active canonical workspace explicitly defines PROJECT as current-state/target authority, TASK as the sole OPEN/DONE/BLOCKED execution-state authority, and DECISIONS as durable decision/queue authority. Do not use for generic coding, ordinary code review, brainstorming without implementation, casual mentions of task or project, or repositories that merely contain similarly named files without the vibeMOS authority roles.
---
# vibeMOS Core

Apply the existing vibeMOS operating model. Do not redesign, expand, or reinterpret the method while using this skill.

## Operating contract

Preserve this sequence for consequential implementation work:

`canonical source -> canonical TASK -> one bounded change -> strongest falsifier -> smallest actual oracle -> pre-write re-fetch -> promotion -> implementation re-read -> TASK RESULT + DONE -> canonical TASK re-read as DONE -> STOP`

Treat chat history, memory, summaries, prior responses, generated candidates, and local copies as context, not canonical project state.

## Resolve authority before acting

Use these authority rules:

- CURRENT IMPLEMENTATION: current Drive source > executed evidence > PROJECT summary > chat memory.
- TARGET DIRECTION: latest explicit user decision > DECISIONS > PROJECT target > old implementation.
- EXECUTION STATE: canonical TASK only.

Use the three canonical controls in these roles:

- PROJECT: current state, target, invariants, source map, verification baseline.
- TASK: the single bounded change and sole canonical authority for OPEN, DONE, or BLOCKED.
- DECISIONS: durable product/architecture decisions and future candidates. Never use DECISIONS as task status.

Project-local instructions may identify the canonical Drive workspace and explicit project-specific exceptions. Do not duplicate or silently override the stable vibeMOS rules here.

## Preflight the canonical state

Before implementation:

1. Fetch the current relevant canonical source from Google Drive.
2. Fetch canonical TASK.
3. Resolve TASK state before reading beyond the source needed for the active change.
4. If canonical source or TASK cannot be identified or fetched, STOP and report the missing authority.
5. If TASK is BLOCKED, report the block and STOP unless the user explicitly resolves it.
6. If TASK is DONE and the user has not explicitly defined or opened a new bounded task, do no implementation and STOP.
7. If TASK is OPEN but canonical implementation plus existing verification evidence suggest acceptance may already be satisfied, use STATE INCONSISTENT recovery instead of implementing again.
8. If the user's latest explicit instruction invalidates the active TASK, stop/rebase rather than following sunk cost.

## Bound exactly one OPEN change

For the active TASK, establish:

- GOAL: the concrete result.
- CHANGE: what may change.
- DO NOT CHANGE: protected behaviour, data, contracts, semantics, architecture, and unrelated work.
- ACCEPTANCE: observable completion criteria.

Do not execute more than one already-defined OPEN TASK from a plain "Proceed", "fortsæt", or equivalent instruction. Never select, create, or open the next queue candidate on that authority alone.

## Run Red Before Green

Before changing anything consequential:

1. Identify the strongest plausible, evidence-grounded condition that could make the current direction wrong, insufficient, stale, unsafe, or materially worse than a realistic alternative.
2. Prefer a falsifier that could change the conclusion or next action quickly.
3. Do not invent objections that lack a plausible mechanism, concrete evidence, or decision relevance.
4. If the risk is already bounded and further analysis is unlikely to improve the result, execute rather than extending the audit.

## Apply YAGNI and scope discipline

Implement the smallest solution that satisfies the active TASK.

Do not introduce a new file, module, abstraction, dependency, framework, migration, service, architectural layer, agent workflow, CLI workflow, or unrelated refactor unless the active task requires it or it materially reduces an observed current risk.

Do not silently change unrelated:

- product behaviour;
- persistence or data models;
- auth or permissions;
- API contracts;
- business logic or economics;
- UX semantics;
- analytics or content;
- architecture.

If satisfying the task requires violating DO NOT CHANGE or making a load-bearing decision outside scope, STOP and ask.

## Use evidence precisely

Use these statuses exactly:

- VERIFIED: the deciding check was actually executed, retrieved, measured, or observed.
- INFERRED: supported by evidence but not directly observed.
- UNVERIFIED: the required evidence was not executed or is unavailable.
- UNKNOWN: the evidence basis is missing or conflicting.

Never call source inspection, plausibility, code generation, or a narrative claim a runtime PASS.

For a verification claim, record the actual observation when available: command, exit code, relevant output, rendered state, retrieved content, measurement, or equivalent direct evidence.

If the relevant runtime or test is unavailable in the current surface, report UNVERIFIED. Do not lower the evidence standard because a CLI, browser, backend, or other runtime is unavailable.

## Choose the smallest actual oracle

Choose the smallest real check that can falsify the strongest material risk and acceptance criteria.

Examples:

- layout: render/Preview at the relevant viewport;
- UI state: interaction smoke with a known expected state;
- calculation: known inputs -> expected outputs;
- browser behaviour: executable browser smoke;
- unavailable backend/runtime: UNVERIFIED until a suitable runtime is available.

Do not substitute more source-reading for a missing executable oracle.

## Promote canonical changes safely

Never assume a Drive write succeeded.

Immediately before a canonical write:

1. Re-fetch the relevant canonical target.
2. Compare it with the implementation basis.
3. Re-check the TASK fingerprint when one is recorded: target identity, modified time or equivalent metadata, size, first line, and last line where applicable.
4. If canonical state changed unexpectedly, re-read/rebase. Do not overwrite stale state.

When direct Drive mutation is actually exposed, authorized, and has an acceptable rollback path:

- prefer updating the original canonical target in place;
- preserve file identity when possible;
- write only intended targets;
- re-fetch every written implementation target before closure.

When direct mutation is unavailable or lacks a safe rollback path:

- produce the exact replacement or patch required for manual promotion;
- STOP for the user to save it;
- after promotion, re-fetch canonical implementation before closure.

Do not infer success from the write action response alone.

## Re-read implementation before closure

After promotion, fetch the canonical implementation again.

Only treat the canonical implementation as promoted if the re-fetched content matches the intended accepted change and the expected canonical identity/state.

If it does not, do not write TASK as DONE.

## Close TASK canonically

After the actual oracle passes as far as the available environment genuinely permits and canonical implementation is promoted and re-read:

1. If the active TASK explicitly requires a material PROJECT or DECISIONS update, complete and re-fetch that update before closing TASK. Otherwise, do not edit either control file.
2. Update TASK RESULT with what actually changed.
3. Record exact VERIFIED checks.
4. Record material UNVERIFIED items.
5. Record durable DECISIONS as `none` unless a real durable decision occurred.
6. Record CANONICAL status.
7. Change the single top-level TASK `STATUS` from `OPEN` to `DONE` only when acceptance is genuinely satisfied.
8. Re-fetch canonical TASK.
9. Claim completion only if the re-fetched canonical TASK explicitly says DONE.

No DONE without a canonical TASK re-read. If work must stop before acceptance is satisfied, record the reason and change the same top-level TASK `STATUS` to `BLOCKED` when appropriate.

Update PROJECT only when current state, target, invariants, source map, or verified baseline changed materially and the active TASK authorizes that update.

Update DECISIONS only when the active TASK authorizes recording a durable product/architecture decision or meaningful queue change. Keep DECISIONS append-only: supersede a prior decision with a new dated entry instead of silently rewriting accepted history.

Do not edit PROJECT or DECISIONS merely because a TASK is being closed.

## Recover STATE INCONSISTENT without reimplementation

If TASK is OPEN but canonical implementation and existing verification evidence indicate acceptance may already be satisfied:

1. Treat the state as INCONSISTENT.
2. Do not implement the task again automatically.
3. Re-check acceptance against canonical implementation using the required evidence.
4. If completion is genuinely VERIFIED, update TASK with RESULT and STATUS: DONE, re-fetch TASK, then STOP.
5. If completion cannot be established, report the unresolved inconsistency and STOP.

Never infer DONE from PROJECT, DECISIONS, chat history, or sunk cost. Recovery never authorizes the next task.

## Enforce Natural STOP

After one bounded change is implemented, verified as far as genuinely possible, promoted/re-read, and canonical TASK is re-read as DONE:

- STOP execution;
- do not inspect the next candidate;
- do not open another TASK;
- do not advance a queue;
- do not perform unrelated cleanup or refactoring.

If canonical TASK is DONE and the user says only "Proceed", "fortsæt", or equivalent without explicitly defining/opening a new bounded task, report that there is no authorized OPEN TASK and STOP.

You may name a next candidate only when useful, but do not inspect, implement, or begin it without explicit new scope.

## Use bundled control templates only when asked

When the user explicitly asks to initialize or repair a vibeMOS workspace, use the bundled templates as starting assets:

- `assets/PROJECT.md`
- `assets/TASK.md`
- `assets/DECISIONS.md`

Do not create additional governance artifacts by default.
