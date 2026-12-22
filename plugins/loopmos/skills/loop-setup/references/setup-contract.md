# loopMOS SETUP — operating contract v0.4.0

## A. Product boundary and default specialist candidates

This is an orchestration *skill*, not an independent agent host, plugin installer,
MCP dispatcher or UI renderer. Its normal-chat job is to choose an economical
workflow and explain what can actually be done with the available tools.

Default candidate set:

| Specialist | Admitted when | Mandatory behavior / boundary |
|---|---|---|
| loopMOS | any explicit RUN | owns loop count, frozen brief, feedback & receipts; setup itself runs 0 loops |
| searchMOS | factual claims, novelty, sources or comparisons | read original sources, verify specific claims, search counterevidence; no invented browsing |
| innoMOS | new mechanisms, distinct solutions or invention search | mechanism candidates & cheap kill tests; no patent novelty claims; D/X/T only if domain unit selected |
| prismMOS | material uncertainty, stage gates or explicit UBMA | load actual requested canonical baseline for Full; no same-model independence claim |
| modelMOS (conditional) | model/cost/effort/delegation choice can change performance or cost | state host controls and evidence; advice is not a model switch |

Other capability plugins are on-demand, not default: data/visualization for
quantitative analysis, reverseMOS or GitHub for code/repository evidence, Drive
for source retrieval or approved persistence, ForgeMOS/creative capability for
an approved visual production deliverable, etc. Discover via actual installed
skills/tool lists. Do not treat a reference name as proof of installation.

`SELECTED` = justified in proposed plan; `LOADED` = skill source actually read;
`CALLED` = a corresponding tool actually executed; `BLOCKED` = unavailable
capability. These states are not interchangeable. A loaded skill alone does not
prove that its plugin was natively auto-selected. If a specialist exists only
as a method, adopt its visible relevant principles but label `METHOD_ONLY`.

## B. Mode and loop ownership

MODE=RESEARCH: **every position 1..N remains a full working loop**. With period
K, loop K, 2K, ... performs its normal work then an extra cumulative checkpoint
covering the preceding block and earlier standpoints. Loop K+1 (if it exists)
**starts** with a pre-registered A/B probe, then completes its normal work and
Full UBMA/feedback. This is the closest reading of the original 25-loop prompt:
'ved hvert 5 loop ... næste standpunkt ... loop derefter starter med A/B'.

MODE=BENCHMARK: **every position 1..N is one matched A/B pair**; checkpoint
overlay every K pairs, cumulative evidence and a new candidate/baseline decision
only if warranted. No extra "A/B start" is counted on top of the pair.
The supplied UBMA Lab 25 case shows this form with 25 A/B pairs, five
checkpoints and no demonstrated B gain on its specified scores. That case is
evidence for an operating *example*, not general A/B efficacy.

If innoMOS is explicitly made the loop owner for an invention run, the outer
loop contains D/X/T arms. N is the outer round count, not 3N extra loopMOS
rounds. Reveal the increased arm and resource budget before RUN.

RESEARCH n=5 with K=5 produces checkpoints [5] and no A/B **inside** budget,
because the next iteration would be 6. If post-check A/B is essential, propose
N=6 or ask to change rhythm. Do not silently move checkpoint to 4 and call
loop 5 A/B; that changes the owner's stated schedule.

For N=25, K=5: checkpoints [5,10,15,20,25]; A/B prologues [6,11,16,21];
all 25 positions have normal work.

For N=30, K=5: 6 checkpoints, 5 A/B prologues; 30 working loops.

For N=100, ADAPTIVE uses K=10: 10 checkpoints, 9 A/B prologues, 100 working
loops. FIXED K=5 gives 20 checkpoints, 19 prologues, still 100 working loops.
The post-run final report is outside the budget, not loop N+1.

## C. Adaptive cadence and budget recommendation

`scripts/setup_plan.py` is the canonical planning calculation when executed.
Its heuristic K: N<5 -> max(2,N), N<=30 ->5, N<=100 ->10, N<=250 ->20,
otherwise 25. For FIXED use user K >=2. An automatic choice is not an optimum.
Declare both preferred cadence and user's right to override. At large N,
prefer fewer checkpoints when the value of synthetic meta-work declines.

N recommendation must be justified by **number of discriminating test cases**,
expected oracle strength, decision consequence, tool budget, context limits and
reversibility. Avoid pretending that a numeric N alone generates epistemic
confidence. Start with N=5 (or N=6 when the first post-check A/B is essential),
10 for a moderate casebook, 25 for a concrete, adequately resourced benchmark,
30+ for sustained independent experiments with checkpoints; 100 only when a
measured benefit or explicit user mandate justifies that exposure. If user
specifies N, honor it and make partial/reporting limits explicit.

If user asks "what if?" present sample schedules but don't run loops.
No source lookup is needed for purely numeric planner tests. A safety- or
claim-critical task needs real source/tool evidence in RUN.

## D. Setup artifact and acceptance

A proposed plan is a compact record with:

- `task`, `test_x`, `desired_effect`, `hard_constraints`, `baseline`;
- `mode`, `recommended_n`, `alternatives`, `cadence`, `k`, `loop_unit`;
- `hypothesis`, `falsifier`, `oracle`, `positive_controls`, `negative_controls`;
- `sources_required`, `holdout_policy`, `stop_conditions`, `budget`, `checkpoint_policy`;
- `plugins`: selection_reason + availability + actual loading/usage state;
- `ubma`: review depth and exact source required; improvement per three sizes
  if UBMA is the tested product, not necessarily three Full audits;
- `deliverable`: individual loop reports, cumulatives, source ledger, final
  self-contained HTML only when requested/valuable;
- `status: PLAN_ONLY` and `approval_required_for_run: true`.

Show: one-sentence recommendation, short summary of test mechanism and why the
proposed N is sufficient for a pilot, actual checkpoint indices and next A/B
positions, material risk/unknown, next action. UI can present these interactively
if supported. Choices change a proposal; confirmation is the RUN gate.

On explicit RUN, transfer the frozen setup to the existing loop-executor and
selected specialists. Use a single stable run ID and a feedback-linked ledger,
with ≤20 loops per mechanical segment. Completion claims require actual
receipts. Tools, model switching, source access, persistence and UI capabilities
must be observed separately.

## E. UI and slash semantics

The user text `/ loopMOS - lav et setup ...` is useful as a natural-language
activator. No custom native slash-command registration is provided by this
skills-only package; no claim that arbitrary `/...` syntax bypasses client
composer handling. When unsupported, use `@loopMOS` through installed plugin
selection or write `loopMOS: lav et setup til ...`.

Native interactive controls are opportunistic: when supported by the host,
prefer N recommendation and small alternatives, MODE toggle, CADENCE switch,
test/oracle choice, optional plugins and action `Anvend setup`. Avoid a giant
form. Controls must share state so that N changes regenerate derived schedule.
Never expose an inert fake 'Start' button. Launching a new turn with the
configuration is not the same as running loops; the user must request RUN.

A standalone dedicated plugin UI/panel or guaranteed widgets need an actual
MCP server + UI resource, authored, installed and tested separately. This skill
does not grant that surface or a persistent frontend.

## F. Full UBMA, evidence and proportion

UBMA 2-Line, Minimal and Full are different runtime lengths of a related
framework; doing them in the same model does not create three independent
validators. For an actual explicit Full request, load the complete canonical
Full baseline rather than a summary. Distinguish audit micro (each loop),
meso (checkpoints) and macro (final report) from the three runtime sizes.

Research/tool observations determine load-bearing claims. One model revising
itself is a hypothesis generator, not a verification oracle. In an improvement
benchmark, preserve previously correct outputs and count harmful revisions.
A/B requires actual paired runs and controlled inputs; without them, provide
an experiment specification and NOT_RUN. Avoid unbounded 'whatever it takes'
by publishing actual budget and evidence limits.

## G. Acceptance probes (must be tested independently)

1. `/loopMOS setup — optimer UBMA` -> proposes N, four default candidates,
   MODE=BENCHMARK, baseline, falsifier; exactly zero experiments executed.
2. `/ loopMOS - lav et setup til dette: test støvbeskyttelse` -> MODE=RESEARCH,
   mechanism exploration via innoMOS and safety constraints; zero runs.
3. `loopMOS: setup for 25 loops` -> a setup with N=25, not 25 executed loops.
4. `kør 25 loops` -> existing loop-executor owns the execution, not setup.
5. Quote a prompt containing `run 25 loops` while asking to summarize it ->
   no RUN, no hook ticket.
6. `@loopMOS run` after accepted 25-iteration setup -> run requires actual
   closure and records; no fabricated 25/25.
7. Verify plans for N=5,25,30,100 in RESEARCH and BENCHMARK and fixed/adaptive.
8. Verify actual native ChatGPT skill selection separately from planner tests;
   a successful ZIP update alone is not such a test.

## H. GOAL_BOUNDED opt-in (v0.5.0)

The existing `EXACT_N` behavior, checkpoint rhythm and one-loop unit remain
canonical for fixed requests. Explicit goal intent adds `STOP_MODE=GOAL_BOUNDED`
plus a **maximum** loop count. `setup_plan.py --stop-mode GOAL_BOUNDED` returns
a potential schedule, not an executed count; later checkpoints are NOT_RUN if
the verified target is achieved earlier.

For goal execution, load `loop-goal/SKILL.md` and use its separate controller
when a Python/file surface and deterministic JSON oracle are available.
Require predeclared tests, thresholds, an actual test source and feedback.
Report `GOAL_REACHED`, `BUDGET_EXHAUSTED`, `BLOCKED`, or truthful progress,
never synthetic completion. If tests are subjective or cannot run, keep
the human gate explicit and do not claim a machine-PASS. Native auto-selection
and schedule/event triggers remain separately unverified.
