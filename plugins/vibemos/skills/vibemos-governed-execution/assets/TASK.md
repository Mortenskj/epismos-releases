# TASK

> Compatibility template: use only when the project explicitly chooses the legacy PROJECT/TASK/DECISIONS policy profile.

STATUS: OPEN

## GOAL
[The concrete result this one task must achieve.]

## CHANGE
- [What may change]

## DO NOT CHANGE
- [Protected behaviour/invariants]
- unrelated cleanup or refactoring

## STRONGEST FALSIFIER
[One realistic observation that would show the solution is wrong.]

## ORACLE
[Smallest actual check]
Expected: [observable result]
Observed: [raw output - exit code / last lines / rendering]

## PRE-WRITE FINGERPRINT
Target: [file]
Before write: [modified time / size / first+last line]
Re-checked at write: [same fields - match yes/no]

## ACCEPTANCE
- [criterion]

## RESULT
CHANGE: [what actually changed]
VERIFIED: [exact executed checks]
UNVERIFIED: [material gaps]
DECISIONS: [none / durable decision]
CANONICAL: [promoted + re-read / awaiting manual promotion / blocked]

Closure rule: change the single top-level STATUS only after updating RESULT. After writing DONE, re-fetch canonical TASK. No DONE without a canonical TASK re-read.
