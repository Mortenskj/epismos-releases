# Offline receipt input and interpretation — 0.1.2

Read only to prepare or inspect calibration records. The comparator reads a supplied
UTF-8 JSONL file, does no network I/O and does not open evidence_ref targets. It neither
launches workers nor authenticates receipts, grades outputs or calibrates a policy.

## Unit and fields

One row is an entire task for one arm/trial: include routing, copied context, workers,
verification, failed attempts and synthesis. The other arm must use the same case/trial
and equivalent task inputs/tools/source permissions. Keep raw evidence separately.

Required nonempty strings: `study_id`, `task_family`, `case_id`, `trial_id`, `split`,
`arm`, `environment_id`, `acceptance_id`, `data_kind`, `model_requested`, `effort_requested`.
`split` is `calibration` or `holdout`; `data_kind` is `SYNTHETIC` or `OBSERVED`.
`study_id` identifies one frozen protocol/policy comparison, not all project history.
Change it after changing the evaluated policy or decision criterion. One invocation
compares two arms in one study, task family and environment. Do not rename cases to
manufacture independent observations.

Also required:
- `model_observed`, `effort_observed`: actual trace labels or null. Requested values
  must not be copied into observed fields without evidence. For variable routing,
  retain the per-worker trace; a descriptive aggregate label is not a model identity.
- `accepted`, `critical_failure`: boolean or null. True acceptance and a true critical
  failure are contradictory. Null is unknown, not a passing result.
- `total_tokens`: integer 0..2^63-1 or null; `whole_task_metered`: boolean. This integer
  ceiling is a local input sanity bound, not a provider token limit.
- `evidence_ref`: nonempty trace/result identifier for OBSERVED, otherwise null allowed.
  A nonempty reference proves neither existence nor authenticity.

Optional: `total_money` as a finite nonnegative number plus `currency`. Money is
compared only with complete whole-task metering and a single matching currency.
There is no inferred conversion from tokens to money or subscription credits.

Optional strengthened identity: `case_group_id` identifies related tasks/paraphrases;
`input_sha256` is the lowercase 64-hex digest of the exact shared task-input bundle,
not arm-specific instructions. Never hash credentials or include them in that bundle.
Both sides of a pair must agree. Repeated trials keep the same case/acceptance/input
identity. The same case, declared group or identical input cannot cross splits.
Missing identity fields remain UNVERIFIED; hashes do not prove semantic independence.

## Minimal synthetic example

These deliberately invented rows only demonstrate format/arithmetic. No real model,
accepted answer, observed usage or savings is asserted.

```jsonl
{"study_id":"demo","task_family":"demo","case_id":"task-1","trial_id":"1","split":"holdout","arm":"fixed","environment_id":"synthetic-host","acceptance_id":"demo-v1","data_kind":"SYNTHETIC","model_requested":"example-model","effort_requested":"medium","model_observed":null,"effort_observed":null,"accepted":true,"critical_failure":false,"total_tokens":100,"whole_task_metered":true,"evidence_ref":null}
{"study_id":"demo","task_family":"demo","case_id":"task-1","trial_id":"1","split":"holdout","arm":"candidate","environment_id":"synthetic-host","acceptance_id":"demo-v1","data_kind":"SYNTHETIC","model_requested":"example-model","effort_requested":"high","model_observed":null,"effort_observed":null,"accepted":true,"critical_failure":false,"total_tokens":80,"whole_task_metered":true,"evidence_ref":null}
```

Save only those two JSONL rows to `demo.jsonl`; run from the plugin root:

```sh
python skills/modelmos/scripts/compare_runs.py demo.jsonl --baseline fixed --candidate candidate
```

Exit 0 means a descriptive report was produced, NOT that candidate quality passed.
Exit 1 means input/comparison failure. Inspect `quality_signal`, missing data and
`configuration_attribution`. `DECLARED_MATCH` is exact label agreement, not verified
runtime configuration; `REVIEW_REQUIRED` may indicate a real override or an alias.
`cost_per_accepted_result` includes all recorded failures; zero accepted or unknown
quality makes it null. A lower descriptive ratio does not establish equal quality.
`unique_cases`/groups are declared coverage counts, not statistical effective sample
sizes. The tool always returns `NOT_CALIBRATED_BY_THIS_TOOL`. Human/evaluator review
of traces, study design, holdout independence and uncertainty is still necessary.

Optional `stages` shows where a run stopped between request and delivery. Give all
four keys, `route`, `skill_loaded`, `tool_result` and `delivered`, each as `PASS`,
`FAIL`, `NOT_RUN`, `UNKNOWN` or (except `delivered`) `NOT_APPLICABLE`. Use the host's
trace, not the worker's own statement. An accepted run whose delivery failed is
rejected. A missing record counts as `UNKNOWN`.

## Read variation before crediting a change

- `case_results` separates a failure in every trial (`ALL_FAILED`) from `MIXED` and
  from a single run. `effect` gives the direction on that case only; with one trial
  or a `MIXED` arm it may be run-to-run noise.
- `changed_configuration` names requested model or effort when they differ between the
  arms. What the host actually ran is in `configuration_attribution`.
  With a changed skill, or with both listed, the effect belongs to the combination.
- `stage_evidence`: if `skill_loaded_in_all_runs` is false for an arm, its accepted
  answers do not show that the skill produced them.

## Frozen case list: what was planned but not run

Write the list before the first run and keep it unchanged. The arms may be two
models, two efforts or two versions of a skill; use one label per frozen version.

```json
{"study_id":"demo","cases":[{"case_id":"task-1","split":"holdout","acceptance_id":"demo-v1","trials":["1","2"]}]}
```

Use one list and one records file per task family. Add `--cases cases.json` to the command. `coverage` then lists every planned pair
without records as `not_run`, and that split reports `INCOMPLETE_NOT_RUN` instead of
a pass. A run outside the list, or with another split or acceptance ID, fails. If
only one arm ran, record the other with `accepted: null`; an unpaired row fails.
Without a list, coverage is `UNVERIFIED_NO_FROZEN_CASES`: a dropped case is invisible.
The reported `cases_sha256` identifies the list used. It does not prove when the list
was written; keep the commit or receipt that does.

## Optional native Advisor response input — 0.1.4

Save a JSON array of complete, final Anthropic Messages responses separately from receipts.
Do not provide cumulative streaming events as if they were additional requests. From the plugin root:

```sh
python skills/modelmos/scripts/advisor_usage.py final-responses.json
```

This offline helper requires explicit four-category counts and usage.iterations; it rejects
missing usage rather than treating it as zero. It sums iterations without adding the executor
summary again. It reports per-model counters, pending/error/truncated advisor conditions and
never returns task acceptance, verified provenance, money savings or whole_task_metered=true.
Exit 0 means a report was emitted, not successful task execution. Exit 2 means invalid or
incomplete input. Raw advice and encrypted result content are not printed or executed.

Only after reconciling ALL task calls (including manager, verification, retries, aborted calls
with billing evidence and synthesis) may the caller construct the usual whole-task record.
Do not confuse lower monetary price for cached/model-specific tokens with fewer total tokens.
