# Assessment and prioritisation workflow

## 1. Scope the service, not the whole universe
Name the business service/product, users, unacceptable outcomes, data, identities, components, suppliers, operational technology, locations and recovery dependencies. Record exclusions and authority.

## 2. Establish current evidence
Request the smallest evidence set that can change the decision: architecture, asset/identity inventory, external exposure, security configuration, backup/restore results, logging coverage, recent findings/incidents, supplier dependencies and existing risk acceptance.

Never ask the user to paste secrets, full credential files or unnecessary personal data.

## 3. Build exposure scenarios
Use actor-neutral scenarios first, for example:

- stolen or phished account → cloud/email access → privilege escalation → data theft/fraud;
- internet-facing vulnerability → remote access → lateral movement → ransomware;
- supplier compromise/outage → loss of service/data/control plane;
- malicious or erroneous admin action → destructive change → failed recovery;
- poisoned/untrusted AI context → unsafe tool call or sensitive output;
- poorly separated OT/IT or remote access → operational disruption.

State threat basis and what would falsify the scenario.

## 4. Evaluate controls as outcomes
For each material scenario, identify prevention, detection, response and recovery. Inspect implementation and evidence. “Policy exists” is not equivalent to “control works”.

## 5. Prioritise the backlog
Create three horizons:

- **Now:** active exposure, unsupported/internet-facing systems, identity compromise paths, missing recovery proof, incident/reporting clock, unowned alerts.
- **Next:** attack-path reduction and evidence-producing controls that can be implemented/tested in weeks.
- **Later:** architecture transitions, supplier changes and maturity work that need investment/roadmap.

Each item: owner, dependency, effort band, expected risk reduction, evidence/test, rollback/failure condition and review date.

## 6. Executive output
Do not bury the decision in a maturity score. State:

1. strongest material exposure;
2. what is verified versus assumed;
3. three highest-value actions;
4. risk explicitly accepted/deferred;
5. evidence required to close each action.

## Assessment failure tests

- Would the priority reverse if a key assumption is false?
- Is a high score hiding one catastrophic untested dependency?
- Is a control credited because a product is licensed rather than configured/tested?
- Are supplier and recovery dependencies omitted?
- Is “no incident observed” being treated as evidence of prevention?
- Does the plan have owners and verification, or only recommendations?
