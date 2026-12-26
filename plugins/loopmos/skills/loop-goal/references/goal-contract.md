# loopMOS GOAL_BOUNDED v0.5 — operational contract

## Source of authority

`EXACT_N` is unchanged. `GOAL_BOUNDED` is opt-in and must not be inferred from
"25 loops". A maximum is a safety cap, not a promise to run all N. Native
plugin invocation and actual model effort are different host gates.

## Frozen configuration

Supply `goal-config.json`:

```json
{
  "run_id": "case01",
  "max_loops": 8,
  "task": "Repair a local UI fixture",
  "goal": "All predefined checks pass",
  "criteria": [
    {"id":"critical", "description":"No critical errors",
     "oracle":"JSON_VALUE", "pointer":"/metrics/critical_errors",
     "operator":"EQ", "expected":0},
    {"id":"score", "description":"Score at least 90",
     "oracle":"JSON_VALUE", "pointer":"/metrics/score",
     "operator":"GTE", "expected":90}
  ]
}
```

- Limit: 1–10,000 loops, 1–20 distinct criteria; unchanged MAX_N contract
  of SETUP. Thresholds, operators (EQ/GTE/LTE), and pointers are frozen.
- Oracle input: pre-existing test JSON per criterion at
  `RUN/evidence/loop-0001/score.json` (and corresponding index). The JSON
  includes the criterion ID, candidate SHA-256 and metric values:

```json
{
  "criterion_id": "score",
  "artifact_sha256": "<SHA256 of current frozen candidate>",
  "metrics": {"score": 95}
}
```

- JSON pointers use RFC 6901 syntax. `EQ` is type-strict, so `true != 1`.
  `GTE` and `LTE` require numeric observations; a Boolean never qualifies.
- Test receipts must be created **after the candidate** by an actually run
  independent oracle, not generated from expected answers. The controller
  checks bytes/pointer/threshold but cannot prove their provenance.
- No subjective/manual oracle can self-approve. If external criteria are
  absent, report open/plan-only rather than simulate PASS.

## Optional frozen baseline (empty-diff guard)

Add `"baseline_artifact": "<relative path inside the run dir>"` to the config
(same path rules as candidates). `init` stores its SHA-256 in the ledger as
`baseline_sha256`; `status` reports INVALID (`Baseline modified`) if the file or
that field changes afterwards.

- A loop whose candidate bytes equal the baseline gets every criterion
  `UNKNOWN` with reason `EMPTY_DIFF`, regardless of evidence. Unlike missing
  evidence, `record` closes that loop (not PASS, budget is spent), so the run
  cannot reach `GOAL_REACHED` on it. `--no-change-reason` does not waive it.
- It applies to the passing (candidate) side only. It rejects a byte-identical
  candidate; it cannot prove that a changed candidate is a meaningful change.
- Without `baseline_artifact` behaviour is unchanged.

## Machine lifecycle

`init` -> `freeze` -> run tests externally -> `record` -> (repeat or stop). If a necessary test cannot run, use `block --reason ...` to close the attempted run without a fictional loop.

- `init` locks config/hash and rejects an existing ledger.
- `freeze` checks that the artifact is a real file inside the run directory
  and records its current bytes SHA-256. Only one pending loop is allowed.
- `record` reevaluates evidence JSON for all criteria; all UNKNOWN means
  loop cannot close. Any non-PASS criterion prevents goal completion.
- `status` recomputes artifact hashes, evidence hashes/evaluations, config
  hash, feedback digests and receipt chain. Any discrepancy is INVALID.
- On first fully passing iteration: `GOAL_REACHED`. No more loops permitted.
- `block` enters `BLOCKED`, preserves any pending frozen artifact and its hash, and forbids another `record` or `freeze` in that run.
- If loop `max_loops` closes without full PASS: `BUDGET_EXHAUSTED`. It is a
  terminal budget status **not an accepted solution**.
- Missing test, wrong candidate hash, malformed result, missing JSON pointer,
  duplicate key or unsupported type -> UNKNOWN. The origin of a JSON file cannot be verified
  by its content or by a hash alone.
- Finish all tests of a loop before `record`: a result that arrives later makes the ledger INVALID,
  and the error names the file. A measurement over 2000 characters is kept as a hash in the ledger.
- Single writer per run; limit candidate/evidence files to 16 MiB. External
  writes/publication are out of scope; no commands are executed by controller.

## Reporting / verification layers

- `PLAN_ONLY`: configuration but no execution.
- `PROTOCOL_ONLY`: assistant completed meaningful loops but no mechanical
  controller, irrespective of prose claims.
- `MECHANICALLY_VALIDATED_LEDGER_ONLY`: script re-read and validated frozen
  artifacts/evidence/log integrity; it does not attest independent external
  measurement or real product efficacy.
- `GOAL_REACHED`: all recorded, bound JSON oracle predicates PASS; external
  veracity remains limited by the actual test instrumentation and operator.
- `BUDGET_EXHAUSTED`: cap reached; goal not achieved.
- `BLOCKED/IN_PROGRESS`: no valid terminal receipt. Never fabricate future loops.

## Acceptance probes

A. EXACT_N default and fixed schedule unchanged.
B. GOAL_BOUNDED at max=8 exits at iteration 1 on actual check PASS.
C. On missing check, no closure; on failed check at N, BUDGET_EXHAUSTED.
D. Tampering with the candidate/evidence/config invalidates the ledger.
E. A guessed status `PASS` without metric evidence never closes a loop.
F. Loop 2 must apply exact previous feedback digest, and unchanged candidate
   requires a new evaluation with stated reason.
G. Goal-intent must not start an EXACT_N hook ticket.
H. Native ChatGPT routing, UI, and host runs require fresh separate tests.
