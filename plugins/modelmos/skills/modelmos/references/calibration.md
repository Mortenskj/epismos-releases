# Evidence-led selection and calibration (modelMOS 0.1.2)

Read only when the user asks **why this exact model/effort**, asks to calibrate a recurring task family, or supplies actual comparable run receipts. A routine two-line check does not trigger a new model run, research job, file scan, or benchmark. No storage, API account, or model switch is granted by this reference.

## A recommendation is a hypothesis until tested

First filter out infeasible options by **actual host availability, effective model/effort, tools, modality, permissions, context capacity and user constraints**. Distinguish a model-family claim from a specific setting the user can select. A bigger context and high-stakes consequence are not independent proofs that more reasoning effort improves quality.

Describe **why**, in this order:
1. **Decisive task requirement:** what is hard here (interdependent reasoning, tool execution, visual analysis, verification, or separable parallel work) rather than adjectives such as “complex.”
2. **Comparison:** the plausible cheaper/lower-effort alternative and the specific way it could fail acceptance. If no meaningful alternative exists in the host, say so.
3. **Evidence:** HEURISTIC, OBSERVED, or LOCALLY_CALIBRATED for the **selection decision**, using the rules below. State UNVERIFIED when actual configuration is unknown. Do not imply measured superiority from a model name or earlier self-critique.
4. **Next falsifier:** the smallest matched check that could invalidate the proposed upgrade when decision-relevant. Do not run it without task authority/budget.

Separate **eligibility** (the option has the required tools/input support) from
**comparative performance** (it works better at the required quality/cost). Provider
support documentation establishes the former, not the latter. If no task-grounded
advantage over an eligible alternative is known, say so; do not invent a failure
condition to justify a premium recommendation. Unknown costs do not identify the
cheapest option. Untested but reasonable choices remain usable as HEURISTIC advice.

To attribute a difference to effort, compare the same actual model at two supported
efforts with the other conditions fixed. If model and effort both change, the result
concerns the combined configuration, not the causal contribution of either setting.
For a routing-policy comparison, freeze its policy/version and include all workers;
variable worker models are not evidence for one fixed model being superior.

Selection evidence labels:
- **HEURISTIC**: reasoned task-to-capability fit only. This is the default, including when data is missing, heterogeneous or unverifiable.
- **OBSERVED**: directly evidenced outcomes from one or more named task runs, but without a sufficient matched comparison for this specific decision. A completed run is evidence about that run, not about alternatives.
- **LOCALLY_CALIBRATED**: a task-family/host-scoped recommendation supported by independent, matched comparisons (including an out-of-sample/held-out check), predeclared acceptance criteria, total-workflow accounting, and an uncertainty assessment appropriate to sample size. Name the study/evidence and bounds. The mere presence of records, a calculator PASS, or two agreeing models does **not** award this label.

Separate a second axis: **TASK_ACCEPTED** means this *one* executed result passed its acceptance check. It neither proves the recommended model was optimal nor upgrades selection evidence to LOCALLY_CALIBRATED.

## Minimum comparison protocol

Start with a suitable **fixed-model/effort baseline**, not a strawman expensive option. Compare the same pre-frozen tasks and acceptance tests with a candidate configuration/routing policy. Treat the same model at different reasoning efforts as two configurations. Randomize arm order where practical; keep host/version, tools, source bundle, modalities, privacy scope and evaluator consistent. Use an evaluator independent of the producing arm when judgment is subjective; prefer deterministic checks. Preserve failures and retries. Separate calibration cases from held-out cases at the task/source-group level, including paraphrases and repeated trials. Do not select a threshold on the held-out set. Freeze the policy and acceptance before testing; after tuning on a holdout result, that set is development evidence and a new untouched set is needed. Repeated trials do not create independent task coverage.

A fair unit is **one complete user task**, not an isolated worker call. Count manager/routing, repeated context, workers, verifier, repairs/retries and synthesis in the candidate total. Report token totals, subscription credits, monetary spend and latency separately (if measured); do not convert between them without verified prices/accounting. Usage `UNKNOWN` is not zero. Compare total tokens only when scopes match; token savings across models are not proof of lower money or credit spend.

Use a small task-family register only if run evidence is **actually accessible**. A local JSONL file is an optional portable record for a capable host. Do not infer persistent storage from the skill. Do not automatically scrape chats, create a service, or log private prompts/content. Store identifiers and aggregate measurements, not source text or credentials; protect access and minimize retention. User-provided records are evidence claims until checked against their actual traces/results.

Use the [receipt format and runnable example](receipt-format.md) when preparing inputs. A limited, standard-library-only score helper is available at `../scripts/compare_runs.py`. It checks paired receipt consistency and computes descriptive totals; it does **not** launch models, judge answers, verify receipt authenticity, establish statistical non-inferiority or certify savings. It **never** auto-updates a policy. Fixtures marked SYNTHETIC must never be treated as empirical calibration.

## Automatic routing and Advisor accounting

For automatic work apply [automatic admission](automatic-execution.md). Distinguish an
evidence-supported expectation from a guarantee about an unrun task. No synthetic record,
boolean declaration, same-model audit or descriptive comparator output promotes a policy.
For Advisor strategy include nested provider usage; see [Advisor](advisor.md). Compare
the routed task with both an adequate direct setup and, when relevant, reduced effort on
the stronger model. Count checks, retries, cached inputs, routing and synthesis. Any
margin/non-inferiority threshold must be fixed before evaluation, not tuned on the holdout.

## Decision gate and reporting

When calibration evidence exists, identify the smallest adequate tested configuration **for the matching family/host/conditions**, not globally. If a candidate has an unresolved critical failure, inadequate acceptance or incomplete all-in usage, do not call it cost-effective. Small-sample improvements are a pilot signal, not universal superiority. For missing/shifted data fall back to HEURISTIC and state why.

Preserve the original two-line check format: append `BASIS: HEURISTIC/OBSERVED/LOCALLY_CALIBRATED` to the explanation line only when material, plus one concrete comparison or case reference. An explicit “why?” request may receive a short explanation with task evidence, alternative and falsifier. No verbose default report.

**Stop:** no mandatory self-scoring on every user message, no recursive reviewer swarm, no learning from synthetic logs, and no claims about actual model/effort switches without host evidence.
