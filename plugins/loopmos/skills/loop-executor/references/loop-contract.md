# loopMOS loop contract v0.3

## Goal

Turn an explicit natural-language loop directive into bounded, auditable iterative
work. The controller validates sequencing, frozen artifact bytes, declared
feedback application, criteria coverage, and completion count. It does **not**
prove that a qualitative judgment is objectively correct.

## Frozen run state

A run freezes: `run_id`, `requested_loops`, `task`, `objective`, `constraints`,
`criteria`, `policy`, `context_mode`, and optional `loop_unit`. Changing these
requires a new run rather than silently rewriting the ledger.

## Iteration lifecycle

Each executed loop has two controller phases:

1. **GENERATE/FREEZE** — produce the candidate, save it inside the run folder,
   and freeze a descriptor. The controller hashes the actual artifact bytes.
2. **EVALUATE/RECORD** — evaluate the frozen candidate, cover every frozen
   criterion, record concrete feedback, and close the loop.

For loop 2+, the descriptor must cite the previous feedback digest and state how
that feedback was applied. If the artifact bytes are unchanged, the descriptor
must give a `no_change_reason`; verification-only loops are allowed but silent
no-op padding is not.

A frozen artifact or canonical receipt changing later invalidates the ledger.
File hashes are integrity checks against mutation; they are not a cryptographic
attestation against an actor who can rewrite the entire ledger and all hashes.

## Completion invariant

`COMPLETE ⇔ closed == executed == requested_loops` and the ledger passes integrity
validation. A failed criterion can still occur in an EXECUTED loop; execution
completion and solution quality are separate claims.

`NOT_RUN` requires a concrete reason. An EXECUTED loop cannot follow a NOT_RUN
predecessor because the immediate feedback chain no longer exists. Close the
remaining slots honestly as blocked or start a new related run if the blockage
is later resolved.

## Same-turn protocol for normal ChatGPT

When no executable controller is available, run all requested iterations inside
the current assistant turn. Freeze these values before loop 1: requested count,
task, objective, hard constraints, success criteria, and any domain-defined
`loop_unit`. Maintain a compact internal execution ledger with one closed receipt
per loop:

- `iteration` — exact 1..N sequence;
- `evaluation_signal` — the concrete failure, uncertainty, test result, or
  verification result that informed the loop;
- `feedback_delta` — what must be preserved or changed next and why;
- `feedback_used` — for loop 2+, which preceding delta was applied;
- `status` — `EXECUTED` or `NOT_RUN`.

A same-turn loop counts only after execute → evaluate → feedback. Loop 2+ counts
only if it actually applies the immediately preceding feedback, unless the active
domain method defines a stricter parent relation. Do not manufacture different
wording to pad the count. An unchanged candidate can count only as a verification
loop when a concrete new check was performed and its result is recorded.

Because this fallback is model/skill execution rather than an external runtime
attestation, report `PROTOCOL_ONLY`. `COMPLETE` means the requested semantic
iterations were executed under this protocol; it does not mean a host-level hook
or independent process proved them. Do not invent hashes or file receipts.

If an executable controller is genuinely used and its final integrity check
passes, report `MECHANICALLY_VALIDATED`. This label proves the controller's count,
order and frozen-file integrity only, not the objective correctness of qualitative
evaluation.

## Hook ticket

On supported local Codex/ChatGPT Work runtimes, a trusted `UserPromptSubmit`
hook may create a per-turn ticket under `PLUGIN_DATA`. Initialize the controller
with `--ticket <path>` to keep that ticket synchronized with ledger state. A
`Stop` hook may request one continuation while the ticket remains incomplete;
a second stop does not loop indefinitely and must surface honest partial status.
A ticket is routing state, not completion evidence. Before accepting ticket status
`COMPLETE` or `PARTIAL`, the Stop hook reloads the attached controller state and
validates its frozen configuration, canonical receipts, artifact hashes, loop count,
and run identity. A terminal ticket without a valid ledger remains unverified.

Hooks are a surface-specific guardrail. They are not assumed on web/mobile or
cloud-only execution. Skill routing and the controller contract remain the
portable fallback. The active ticket is session-scoped so a Stop continuation
can change turn ID without losing state. Only one automatic continuation is
allowed; afterwards the active pointer is retired. `Interrupt` marks a pending
ticket interrupted and retires it. A new explicit loop request marks an older
unfinished active ticket `SUPERSEDED` rather than silently reusing it.

## Multiple directives and domain workflows

Use `composition.md` as the detailed arbitration rule. Each explicit count has one
loop owner. loopMOS controls count and closure but does not redefine a selected
domain workflow's unit. Evaluation overlays such as UBMA or QA belong inside the
current loop unless separately budgeted. Do not infer nested multiplication.
Multiple clearly scoped directives are separate runs; competing unscoped counts
remain ambiguous until their scope is resolved.

## Limits

One ledger supports 1–20 loops. Larger requested budgets must be split into
explicit chunks of at most 20 while preserving the user's total requested count.
The chunk boundary is bookkeeping, not permission to reduce or expand the budget.
Controller-referenced files are confined to the run directory and capped at
64 MiB each. Use one controller writer per run; atomic file replacement protects
normal updates but is not a multi-writer transaction protocol.
