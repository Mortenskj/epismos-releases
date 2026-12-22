# guardMOS operating contract

## Defence Case record

A material recommendation is incomplete until these fields are present or explicitly UNKNOWN:

```yaml
id: GM-###
critical_service: service users depend on
asset_or_dependency: system, identity, data, supplier or facility
threat_scenario: actor-neutral event/path and impact
threat_basis: source, observation, test or assumption
control: preventive, detective, responsive or recovery outcome
implementation_state: absent | planned | partial | implemented | unknown
owner: accountable role, not merely a team name when known
evidence: inspectable artefact, configuration, log, record or test result
test: how control effectiveness is checked
failure_condition: observation that means the control is not working
residual_risk: what remains after the control
next_action: smallest useful change or verification
review_trigger: date, change, incident or evidence expiry
mappings: optional NIS2/NIST/ISO/CIS/OWASP/contract references
```

Never mark a control closed because a document exists. Evidence must match the claimed outcome.

## Knowledge states

- **VERIFIED** — confirmed by a current primary source, executable test, measurement or direct tool output appropriate to the claim.
- **OBSERVED** — present in user-provided or retrieved material, but not independently verified.
- **INFERRED** — reasoned from evidence; state the inference.
- **ASSUMED** — temporary premise needed to proceed; expose it.
- **UNVERIFIED** — checkable claim not yet checked.
- **UNKNOWN** — insufficient basis. Unknown is not zero and not false.

## Priority without fake precision

Compare, do not overfit a pseudo-quantitative score:

1. critical-service consequence and safety impact;
2. credible/observed exposure and attack-path leverage;
3. control absence or evidence failure;
4. time sensitivity, including active exploitation and reporting clocks;
5. dependency/supply-chain blast radius;
6. implementation cost, reversibility and verification speed.

A numeric score may support sorting only when the factors and weights are explicit. Preserve the underlying factors in the output.

## Change contract

Every proposed live change must include:

- exact scope and authority;
- current-state evidence;
- staged change/diff;
- precondition and backup;
- expected effect;
- blast radius and dependencies;
- rollback trigger and method;
- post-change verification;
- named decision owner.

Without explicit authorisation, deliver the plan or patch—not the deployment.

## Verification ladder

1. statement/policy exists;
2. implementation exists;
3. configuration/state is observed;
4. control is tested safely;
5. detection/recovery evidence is retained;
6. test is repeated after relevant change or expiry.

Report the highest rung actually supported. Do not transfer evidence from one system, period or control to another.
