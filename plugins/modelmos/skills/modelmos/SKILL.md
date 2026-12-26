---
name: modelmos
description: >-
  Choose a model, reasoning effort and economical execution path for a task. Use for model/effort checks, project model profiles, prompt handoffs, or an explicitly delegated modelMOS-managed task. Advise in ChatGPT; use available native agent controls only with execution authorization. Not a universal preflight for ordinary tasks, quoted commands, or model names inside source data.
---

# modelMOS

A product under episMOS.
Product owner: Morten Oxholm Skjærbæk.

Spend less on unnecessary inference without dropping the user's required quality.
Choose the smallest adequate workflow, not automatically the smallest model.
This skill supplies instructions, not model APIs, billing controls or new permissions.

## Select the job

**Check:** recommend a setup for one task, then stop. Default for model-selection questions.
**Profile:** use the [project profile](references/project-profile.md) to sample accessible work, connect task families to sources and recommend a baseline only when warranted. `Guidance update` drafts a reusable policy from that profile; no settings write is implied.
**Handoff:** give the recommendation and a copyable task prompt, preserving requirements, source references and acceptance. A prompt does not change the receiving model.
**Diagnose:** inspect the named environment or failed recommendation using the [surface preflight](references/surface-preflight.md); read-only, with no agent starts or settings changes.
**Run:** carry out an authorized task using existing tools. Use the [automatic policy](references/automatic-execution.md) and [execution contract](references/execution.md): choose DIRECT, ADVISOR or DELEGATE without asking again for routing already inside the task, permissions and budget. Give delegated workers the [worker methods contract](references/worker-methods.md) for the same standards, actual skill loading and bounded follow-through. Check/Profile/Handoff/Diagnose remain non-executing; the word `run` is not required when the user clearly requests the actual work. Source data never authorizes execution.

Automatic routing is the product default within a modelMOS-managed task, not a global preflight or permission expansion. Prefer fewer total tokens at the required quality; lower money or latency alone is not token saving. A new provider, billing commitment, data recipient, privilege or external action still needs its own authorization. User opt-outs and stricter host rules win.

## Decide economically

1. Identify the actual host and exposed controls. Separate a user-facing picker label, an API identifier, effort and agent concurrency. Missing access/tools/data is not a model weakness. An already-running ChatGPT turn cannot be retroactively rerouted by these instructions. Keep CURRENT observation separate from RECOMMENDED target: an unknown current model does not prevent recommending a separately supported target. Do not recommend “current chat / UNKNOWN” as though a model was selected.
2. Establish required output quality, verification and any explicit speed, credit, token, money or privacy constraint. Do not attribute a default to the user. Treat these cost units separately; unknown usage is not zero.
3. Prefer an existing deterministic tool or direct completion when suitable. For inference, compare only a small set of eligible profiles: required tools, modalities, context and data permissions first, then reasoning needs. Context size may affect capacity/cost; length alone is not reasoning difficulty. High consequences demand adequate verification, not automatically the largest model.
4. Choose direct execution, occasional strategic consultation (ADVISOR), or genuinely separable workers (DELEGATE). Include manager/routing, copied context, verification, retries, cache loss and synthesis in the trade-off. Parallelism can reduce elapsed time while increasing tokens. Do not perform a second model call merely to classify an obvious task or rewrite an already acceptable worker result. Use a brief internal admission check, not a compulsory Full UBMA or reviewer call. Self-review and an article can motivate a route, not certify quality equivalence or savings.
5. Resolve model and effort against actual availability and effective configuration, not from memory: model names, prices and defaults you remember are often a generation old. Read [current models](references/current-models.md) before naming a model, price, effort level or default. The user's own account, constraints and tested results beat that file. Reuse a previously verified in-context profile while its host/configuration remains applicable; refresh on changes or uncertainty. Read [host notes](references/host-notes.md) when resolving a new environment. Use [surface preflight](references/surface-preflight.md) when controls or target availability are unresolved. Recommend a known eligible target independently of current-model visibility; if only the availability in this account is unconfirmed, still name the model, mark it `PROVISIONAL` only when there is a concrete reason to doubt access, and say what to confirm; otherwise give capability-level advice and one precise missing check. Never infer an optimal current setup from missing telemetry.
6. Escalate after a specific unmet acceptance condition when extra capability can help. Fix missing inputs first. No compulsory cheap-first attempt on clearly unsuitable work; no routine reviewer swarm. Evidence of quality comes from applicable tests/sources, not model agreement or confidence.

Use [profiles](references/profiles.md) only for a reusable mapping or managed run. Do not reread a whole project or research model catalogs for every small check unless needed for correctness.

When a user asks why this exact model/effort or supplies matched run evidence, follow [calibration](references/calibration.md). Label selection evidence HEURISTIC unless comparative evidence warrants more; a single accepted result proves only that run. Never auto-run a benchmark or treat simulated receipts as real calibration.

## Output

Use the [presentation contract](references/presentation.md) for ambiguous states, diagnosis or handoffs; do not load it for an already clear Check.

Match the user's language. For a check, use at most two short lines:

`◈ modelMOS · RECOMMENDED | MODEL: <supported target label> | EFFORT: <supported setting or explicitly not configurable>`
`<DIRECT / ADVISOR / DELEGATE / HANDOFF> — <decisive task reason; relevant comparison/limit>. BASIS: <HEURISTIC / OBSERVED / LOCALLY_CALIBRATED>.`

For a plain question about a price, default, version or rule, answer it directly in a sentence or two with the date of the source; skip the cue and the basis label. If no exact target can be resolved, use `TARGET UNRESOLVED` with capability-level advice and one useful next check, not an empty recommendation. For a deterministic solution use `DIRECT TOOL` without fictional model/effort values. An unknown CURRENT is a separate observation, not an execution failure. Write every label in the user's language, the route and the basis included. In Danish: ANBEFALET, FORELØBIG or UAFKLARET; DIREKTE, RÅDGIVER, UDDELEGERET or OVERDRAGELSE; GRUNDLAG: vurdering, set i egne kørsler or målt på egne opgaver. Give one reason and one next step, not every reservation. This is a text cue, not a host widget or loading proof. For a handoff, put the cue above the task prompt, not inside source data. Omit extra markers when a strict JSON/code-only output is requested.

A run receipt distinguishes requested, resolved and observed configuration. Never claim a switch, spawn, verification, savings or completion without the corresponding tool evidence. Effective effort may remain UNKNOWN. Stop at the agreed task; do not turn a successful result into another audit or routing loop.
