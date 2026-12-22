# Incident response

## First response frame

Lead with:

- **incident state:** suspected / confirmed / active / contained / recovering / unknown;
- **critical service impact and safety risk;**
- **immediate safe actions;**
- **do not do;**
- **evidence to preserve;**
- **decision owner and escalation path;**
- **earliest potentially applicable reporting clock.**

## Immediate safe actions

1. Establish an incident commander and secure out-of-band communications.
2. Record detection/awareness time, observations, actions, owners and evidence hashes where feasible.
3. Preserve relevant identity, endpoint, cloud, network, application, email, supplier and administrative logs before retention windows or attacker action removes them.
4. Bound affected services, identities, data, suppliers and privileged/control-plane access.
5. Choose containment deliberately: account/session isolation, network/service isolation, blocking or shutdown can reduce harm but can also destroy evidence or disrupt critical operations.
6. Protect recovery: verify backup isolation, recovery credentials, clean build media and dependencies before restoration.
7. Engage internal security/IT leadership, legal/DPO, communications, insurer, supplier and competent authorities according to the actual situation and contracts. guardMOS does not contact them.

## Do not do by default

- do not delete artefacts/logs or “clean” systems before evidence needs are assessed;
- do not broadly reboot, rotate or reimage without understanding blast radius and attacker persistence;
- do not use a compromised channel for incident command;
- do not pay, negotiate, attribute or communicate publicly based on model advice alone;
- do not assume patching removes an already-established attacker;
- do not declare containment/recovery without verification.

## Reporting-clock overlay

Applicability must be assessed by qualified owners using current sources:

- **NIS 2:** significant incidents may trigger staged notifications; use current Danish guidance and sector authority.
- **GDPR:** a personal-data breach generally requires notification without undue delay and, where feasible, within 72 hours after awareness unless it is unlikely to pose risk. The actual risk/applicability decision belongs to the data controller/DPO/legal function.
- **CRA:** manufacturers of products with digital elements have phased reporting duties for actively exploited vulnerabilities/serious incidents from 11 September 2026; verify current Article 14/implementation details.
- **Contracts/insurance/sector rules:** may impose earlier or different duties.

Show the earliest plausible clock and the assumption behind it. Do not postpone operational containment while arguing about labels.

## Recovery and learning

- define clean-state criteria and trusted restoration sources;
- rotate/reissue credentials from a trusted environment in a controlled sequence;
- validate eradication, identity/session state, external exposure, monitoring and restored service;
- monitor for recurrence and verify business function, not just server uptime;
- convert root causes and response failures into owned Defence Case controls with tests and deadlines;
- preserve a decision/evidence timeline suitable for legal, regulatory, insurance and internal review.
