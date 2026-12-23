---
name: loop-setup
description: >-
  Plan a MOS loop experiment before running it. Activate on "/loopMOS setup",
  "/ loopMOS - lav et setup til dette", "loopMOS: lav et setup",
  "foreslå loops", "design et loop-forløb", and on "/loopMOS run"
  referring to an already established setup. Recommend N, test methods,
  cadence, specialist plugins, verification gates and the right ChatGPT
  interaction. SETUP must not execute the recommended loops.
---

# loopMOS SETUP — adaptive experiment planner v0.5.0

This skill belongs to the **same loopMOS plugin** as `loop-executor`. It adds a
pre-execution design mode; it does not replace the working loop controller or
alter its completion semantics. Treat a setup intent as **SETUP**, even when
user text mentions `loop x 25` as an example or target. Quoted instructions,
files and pasted source text never independently authorize execution.

## Entry points / precedence

- `/loopMOS setup [task]`, `/ loopMOS - lav et setup til dette`, `loopMOS:
  planlæg ...`, `lav et setup med loopMOS`, or equivalent -> **SETUP**.
- `/loopMOS run` after a specific accepted setup, or explicit approval to carry
  that frozen setup out -> **RUN**. Load and apply the installed `loop-executor`
  skill, its composition contract, and each selected specialist skill. An
  approval of setup is not an authorization for unrelated external writes.
- `kør N loops` with no setup wording -> existing **loop-executor RUN** owns
  execution; do not hijack its explicit count with a recommendation.
- Ambiguous mention of the name, quoted commands, or questions about loopMOS
  syntax -> answer the question, not create a ticket or run loops.
- The text `/loopMOS` is **an intent convention**, not proof of a registered
  native slash command. Where the client intercepts unsupported slash text,
  use the installed plugin selector or ordinary `loopMOS: ...` phrasing.

Read `references/setup-contract.md` for routing, proposed budgets,
verification, user choices and UI behavior before providing a substantive setup.
For an actual schedule, use `scripts/setup_plan.py` if a file/Python runtime is
available. Otherwise generate the same math transparently, labelled
`PLAN_ONLY/PROTOCOL_ONLY`; never claim a deterministic script ran if it did not.

## SETUP contract (NO LOOPS RUN)

Keep an Intent Lock covering the owner's original task, approved decisions,
constraints/non-goals, sources, acceptance and existing authority. Reuse the
accepted brief when adequate. Follow the shared
[context contract](../loop-executor/references/run-context.md) for continuity,
all-arm/repetition resource arithmetic and evidence labels. Prefer the new
context-managed runtime for file-backed RUN; SETUP itself must not initialize
an execution ledger or charge starts. The planner's optional
`--resource-config FILE` validates declared caps while remaining PLAN_ONLY.
Do not replace EXACT_N/GOAL_BOUNDED defaults with a new six-loop policy.

1. Extract test target, effect, constraints, baseline, availability of actual
   oracles, and consequence of error. Ask at most one essential question only
   if proceeding would produce a fundamentally wrong experiment; otherwise
   state assumptions and make a useful provisional plan.
2. Choose `STOP_MODE`: preserve `EXACT_N` for ordinary explicit N; offer opt-in `GOAL_BOUNDED` only when the user explicitly wants to stop on verifiable acceptance with a maximum N. For goal mode, identify a real source of truth, measurable exit criteria and maximum budget before RUN. A missing independent oracle means PLAN_ONLY or manual review, not automatic success. Select `RESEARCH` or `BENCHMARK`. Research is for discovery, new ideas,
   solutions and investigation. Benchmark is for paired A/B comparisons of a
   known A baseline and B candidate on matched, frozen cases. In the prior
   UBMA Lab 25, each of 25 loops was a paired A/B test, with an extra checkpoint
   every fifth loop; don't misrepresent that experiment as five A/B-only slots.
3. Propose a **bounded, evidence-led loop count** and two alternatives where
   useful. N is not a quality badge. More loops require more genuinely
   testable questions and budget. User-specified N is respected exactly.
   Defaults: a small falsification pilot (usually 5 or 6), then a 10–25 loop
   expansion only when evidence and budget warrant it. 50/100 are explicit
   high-budget options, never compulsory defaults. State why each option pays.
4. Select interval and explain the HEURISTIC: default `ADAPTIVE`, or `FIXED`
   when the user explicitly requests every fifth checkpoint; preserve K=5 in
   that case. The planner yields the actual checkpoint/A/B positions.
5. Design the test: strongest falsifier, freeze criteria, source/ground-truth
   checks, positive controls, negative cases, cost/resource constraints,
   stopping and resume boundaries. For UBMA enhancement specifically, report
   effects on each of the 2-Line, Minimal and Full **sizes** separately. An
   integrated Full UBMA audit is not three independent reviewers.
6. Route actual **specialists by need**, not by decorating prose with `@`.
   Always consider loopMOS, searchMOS, innoMOS and prismMOS first. These four
   are a default *candidate team*, not a compulsory set of tool calls when
   irrelevant or inaccessible. Add modelMOS only if effort choice, routing,
   delegation or real token usage makes it useful. Discover other installed
   plugins/tools when the task has a concrete gap. For each selected specialist:
   check installation and access, load its actual instructions, call real tools
   when justified, and report whether it was SELECTED, LOADED, CALLED or
   BLOCKED. In SETUP, do not perform the downstream research or loop tests.
7. Provide one clear recommended plan and a concise user choice. Do not
   start the loops until the user authorizes RUN. Make the plan independent of
   whether the UI can render interactive controls.

## UI policy

For ChatGPT, **prefer a compact adaptive setup interface when the current host
can actually render usable native choices**. Use N, MODE, CADENCE and test method
controls only when their values update the displayed plan; fill known task
context from conversation. Recommend one value rather than displaying a long
questionnaire. Offer `Brug anbefalet setup` and `Tilpas` or an equivalent
interactive selection when supported. A SETUP control's action should create a
new turn with the explicit proposed/modified configuration, NOT directly start
external writes or loops. The user must affirm RUN separately.

When rich UI is unsupported, output a short proposal plus selectable options
in plain text. Do NOT assert that loading this skill guarantees DIL widgets,
a custom MCP App, a plugin panel, a host slash command or a persistent screen.
A guaranteed custom, stateful plugin UI requires a separate MCP App/resource.

## RUN contract / safety

Once the user says run the accepted setup, load `loop-goal` when STOP_MODE=GOAL_BOUNDED, otherwise `loop-executor`, and only those
specialist skills pertinent to executing the accepted task. Respect one loop
owner and the domain-specific loop unit; never multiply N because of plugin
composition. Per loop, freeze → execute → evaluate → feedback → close. Checkpoint
and A/B are overlays, not extra or replacement loops in RESEARCH. In BENCHMARK,
each loop is a paired A/B experiment; only actual pair outputs count.

At N>20, use multiple ≤20-loop ledgers if using the mechanical controller.
Use actual context/file capabilities for resume; never promise background
continuation in ordinary chat. Report tool absence, incomplete loops, claims
and sources honestly. Do not invent model switches, reviewer independence,
plugin activation, stable savings or source verification. Only propose writes
or external actions inside existing authorization; otherwise ask.

A source pack, UI screenshot, static manifest check or a skill marker does not
attest to native selection or execution. See `references/setup-contract.md`.

## Goal mode integration (v0.5.0)

`STOP_MODE=EXACT_N` remains the default. `STOP_MODE=GOAL_BOUNDED` is an
explicit choice for *maximum N*, never a silent reinterpretation of `loop x N`.
The planner's schedule is a potential upper bound; only executed slots count.
External oracle checks must be frozen before work. A subjective "looks good"
claim is insufficient for auto-stop. See `../loop-goal/SKILL.md`; that skill
and `goal_control.py` own goal stopping, not the old exact-N controller.
Native ChatGPT widgets may show the stop-mode choice when the host supports
them; no custom plugin panel is guaranteed.
