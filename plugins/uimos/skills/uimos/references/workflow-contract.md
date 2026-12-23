# Shared workflow contract

Use proportionately: a small repair may need only the task, change and observed check. A consequential multi-state flow benefits from a structured record. Do not ask the user to fill a form when context already supplies the answer.

## Intent

Actor; situation; desired outcome; supplied request; constraints; evidence class (observed, reported, inferred, assumed); success condition. Record unknowns that matter. Do not invent confidence numbers.

## States and action

Name the primary journey and applicable states. For each meaningful transition, record trigger, starting state, next state, feedback and recovery. Distinguish business data, request execution, permissions and retention when they differ. Define simulated behavior explicitly.

## Decision

Record the smallest useful design change, why it fits the task, incumbent system reused, any dependency/asset origin, and the material condition that could make it fail. Alternatives are required only when they affect a real decision.

## Evidence

For each named check record method, environment, observed result, artifact locator and status: PASS, FAIL, NOT_TESTED or NOT_APPLICABLE with reason. Store source support separately: a normative requirement, empirical finding, maintainer instruction, community signal or uiMOS proposal is not proof of product behavior.

Do not use NOT_TESTED as a hidden pass. A blocked required journey is unresolved. Do not treat every theoretical untested combination as a release blocker; compare it with the agreed task, consequence and supported environment.

## Handoff

Deliver requested artifact/change; main behavior and decisions; actual verification; material remaining limitation. If work is blocked, finish unaffected work first and name the precise missing access, evidence or authorization. Keep private data out of ordinary evidence artifacts; use minimized or synthetic fixtures.
