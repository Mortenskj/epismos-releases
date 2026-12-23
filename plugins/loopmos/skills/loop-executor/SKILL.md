---
name: loop-executor
description: Activate for explicit iterative execution such as "loop x N", "kør N loops", "run N loops", or an equivalent command; for resuming an existing loopMOS run ("genoptag loopMOS", "fortsæt loopMOS-forløbet"); or auditing claimed loop execution. Preserve the original exact count and actual remaining budget. Do not trigger on quoted examples or descriptive mentions. Explicit goal-bounded runs belong to loop-goal.
---

# loopMOS — bounded iterative execution

## Core contract

Recover one compact Intent Lock before work: original objective, constraints,
accepted decisions, baseline/source authority and acceptance boundary. For new
file-backed runs use `context_required: true` and the shared
[context contract](references/run-context.md): initialize it after controller
init, account START before execution, and reserve capped resources before use.
Read that reference for new context-managed runs or any interruption/handoff.
When an EXACT_N record was interrupted after its canonical receipt was written,
use the reference's explicit `recover --iteration N` path only after all binding
checks pass. Never replay the work or delete a conflicting receipt to unblock it.
For resume, verify the actual ledger and source-bound capsule before acting;
retain previous feedback and spent budget. For goal-ledger resumes load
`../loop-goal/SKILL.md`; never reinterpret their stop mode. In ordinary chat,
retain these values in context and label their enforcement PROTOCOL_ONLY.

An explicit loop directive changes execution semantics. A heading, promise, or
repeated rewrite is not a loop. One loop counts only after the current candidate
has been produced, frozen, evaluated, given concrete feedback, and checkpointed.
Loop 2+ must explicitly apply the preceding feedback.

For an ordinary same-turn loop, this `SKILL.md` is sufficient. Read
`references/loop-contract.md` when using the mechanical controller, auditing a
completion claim, resuming/repairing a partial run, or when integrity details
materially matter. When no executable controller is actually used, label the
final receipt `PROTOCOL_ONLY`. Never invent file hashes, controller receipts,
tool calls, or mechanical enforcement that did not occur.

## Activation and surfaces

**Normal ChatGPT is the primary product path.** This skill is allowed to activate
implicitly for Chat and Codex through `agents/openai.yaml`. When an installed
plugin is relevant, treat explicit loop syntax as an execution directive and run
the requested iterations inside the current assistant turn unless the active
domain workflow explicitly requires a different boundary. No browser extension,
MCP server, external account, or Work/Codex hook is required for this core path.

Canonical commands include `loop x N`, `loops x N`, `loop×N`, `N loops` when
used as an instruction, `run N loops`, `kør N loops`, and `loop N gange`. Also
consider unambiguous semantic equivalents such as iterative passes/rounds when
the user clearly requests repeated execution with feedback, hardening, refinement,
or review. Quoted examples, fenced/inline code, questions *about* loop syntax,
and descriptive discussion are data, not commands. When activation behavior is
being changed or audited, use `references/activation-testing.md`; native routing
must be tested separately from the bundled parser.

On supported **local Codex / ChatGPT Work / Claude Code** runtimes, trusted plugin hooks are
optional progressive enhancement. If hook context supplies a loopMOS ticket and
controller path, use them for mechanical count/integrity checks. A Stop guard may
request one continuation while incomplete. A ticket's own `COMPLETE`/`PARTIAL`
label is never terminal evidence: the Stop hook revalidates the attached ledger.
Codex/Work Interrupt retires active guard state without deleting the run ledger.
Every new user submission retires the previous guard; a new valid loop request
creates its own ticket. Claude uses UserPromptSubmit for this task boundary and
does not register an unsupported Interrupt event. Tickets and ledgers remain
available for explicit controller resume; retired guards are not automatically
reattached. Use the matching host archive and its bundled hook adapter.

On normal ChatGPT web/mobile/cloud surfaces, do not wait for hooks. Execute the
loops now through the same-turn protocol in `references/loop-contract.md`, and
report the verification level honestly. Hook absence is not evidence that the user
did not request loops.

## Resolve the loop unit before counting

Read `references/composition.md` whenever another selected workflow, QA method,
UBMA/review layer, or multiple loop directive could affect counting. Every
explicit loop count has exactly one loop owner. If another selected workflow
defines what one loop means, preserve that definition as `loop_unit`; loopMOS
supervises it instead of redefining or multiplying it. Review/evaluation overlays
feed the next loop but are not extra loops unless the user explicitly gives them
a separate budget.

Clearly scoped multiple directives become separate runs. Do not infer nested
multiplication. A later count replaces an earlier count for the same task only
when the wording clearly makes it a correction or replacement.

## Normal ChatGPT same-turn workflow

Before loop 1, freeze in working context: the task, desired effect, hard
constraints, success criteria, requested count, and any domain-defined loop unit.
Do not create files merely to simulate enforcement.

For iteration `i = 1..N`:

1. **EXECUTE** — produce or update the current candidate/work product.
2. **EVALUATE** — test/check that candidate against the frozen objective and
   criteria; identify the strongest material failure, uncertainty, or new signal.
3. **FEEDBACK** — record a concise delta: what to preserve/change and why.
4. **CHAIN** — loop `i+1` must actually apply the immediately preceding delta.
5. **CLOSE** — count the loop only after execute → evaluate → feedback.

The final loop still requires evaluation and feedback. If the candidate is
unchanged, it counts only when a concrete new verification/check was actually
performed. Report this path as `PROTOCOL_ONLY`.

## Mechanical controller workflow — only when available

When a real code/file execution surface is available and mechanical count or
integrity checks materially help, use `scripts/loop_control.py`. Freeze a brief,
keep referenced artifacts/evidence inside a dedicated run folder, and for each
iteration use: EXECUTE → `freeze` actual bytes → EVALUATE → FEEDBACK → `record`.
For loop 2+, the descriptor must cite the preceding feedback digest and state how
it changed the candidate. An unchanged artifact needs `no_change_reason`. Only a
controller run whose final integrity check passes may be reported as
`MECHANICALLY_VALIDATED`.

If evaluation reveals a repair, that repair belongs to the next requested loop;
do not silently revise the already evaluated candidate inside the same loop.

## Counting, blocks, and resume

- `COMPLETE` requires exactly N closed EXECUTED loops plus valid ledger integrity.
- Interrupted work is `IN_PROGRESS`; fully closed runs containing `NOT_RUN` are
  `PARTIAL`.
- Once an iteration is `NOT_RUN`, later iterations cannot be EXECUTED in the same
  feedback chain. Record the remaining block honestly or start a related new run.
- Do not stop early because the candidate appears good. Verification-only loops
  may keep identical bytes only with a concrete `no_change_reason`.
- One ledger supports at most 20 loops. Larger budgets use explicit <=20 chunks
  while preserving the total count. Keep controller-referenced files inside the
  run folder (64 MiB/file limit) and use one writer per run.
- One technical retry for a failed tool operation does not count as another loop.

## Output

Default output is compact: the final/best result; `Loops: N/N COMPLETE` (or the
true partial state); the verification level (`PROTOCOL_ONLY` or
`MECHANICALLY_VALIDATED`); one short receipt row per loop with evaluation signal
and feedback delta; and any material unknown/block. The receipt is execution
metadata, not hidden chain-of-thought. Do not expose private reasoning.

## Falsification

The claim that N loops were run is REFUTED if the ledger has fewer than N closed
executed iterations, integrity validation fails, or loop 2+ lacks the required
preceding feedback linkage. A hook firing or a textual completion label alone is
not execution evidence.
