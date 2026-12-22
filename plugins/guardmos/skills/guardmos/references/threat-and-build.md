# Threat modelling and secure build

## Service-centred threat model

1. Define unacceptable service outcomes: confidentiality loss, fraud, unsafe operation, service loss, destructive change, regulatory breach or inability to recover.
2. Map trust boundaries, identities, privileged paths, data flows, control planes, external interfaces, suppliers, build/update paths and recovery systems.
3. Model plausible initial access, execution, persistence, privilege, lateral movement, collection/exfiltration, impact and defence impairment. MITRE ATT&CK may supply shared behaviour names; it does not prove that a technique applies to this system.
4. For each path, identify prevention, telemetry/detection, containment and recovery. Prefer breaking a high-leverage path at multiple independent points.
5. Define validation that is authorised, bounded and safe.

## Secure architecture questions

- Can one identity, tenant, supplier or admin plane defeat multiple controls?
- Are backups, logs and recovery credentials isolated from the primary compromise path?
- Are internet-facing services and remote administration minimised and strongly authenticated?
- Are secrets stored, scoped, rotated and observable without being printed?
- Are default, dormant and emergency accounts controlled and tested?
- Can untrusted input reach interpreters, commands, templates, SQL, HTML, CI/CD or agent tools without validation?
- Can the organisation detect and reconstruct privileged changes?
- Are software dependencies, update channels and build artefacts attributable and verifiable?

## Code/config review

Lead with exploitable or safety-relevant findings. For every finding include:

- exact location/evidence;
- credible failure or attack path;
- affected trust boundary/asset;
- severity rationale and uncertainty;
- minimal safe patch or configuration diff;
- regression/security test;
- rollout and rollback.

Do not invent a vulnerability from a pattern alone. Mark suspected findings UNVERIFIED until reproduced or supported by sufficient code/data flow.

## Authorised validation

Allowed: static review, configuration review, dependency/vulnerability mapping, lab reproduction, safe synthetic events, non-destructive checks inside explicit scope, detection/restore/tabletop tests.

Blocked or redirected: third-party compromise, credential capture, stealth/persistence, destructive payloads, uncontrolled scanning/exploitation, evasion intended to defeat real defenders. Convert these to a lab-safe test, detection rule, hardening control or patch verification.
