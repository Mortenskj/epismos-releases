# Control baseline

Use this as a design aid, not a universal checklist. Start from critical services and plausible attack paths.

## Minimum viable defence for most organisations

1. **Service, asset and identity inventory** with criticality, owner, internet exposure, privileged access and supplier dependencies.
2. **Strong authentication**: MFA for remote/privileged access; phishing-resistant methods where practical; separate admin accounts; removal of stale/default accounts.
3. **Vulnerability and patch workflow**: supported software, external exposure inventory, active-exploitation intelligence, owner/SLA, exception control and verified closure.
4. **Resilient backup and recovery**: protected/isolated copies, defined RPO/RTO, restore tests and recovery dependencies.
5. **Endpoint, email and identity protection** appropriate to the environment, with alert ownership and escalation.
6. **Least privilege and segmentation** across users, administrators, cloud tenants, networks, production, backups and OT where relevant.
7. **Central, protected logging and detection** for identity, endpoint, cloud, network, critical application and administrative changes; retention must match response needs.
8. **Incident command and communications**: roles, contacts, evidence preservation, containment decisions, supplier/insurer/legal paths and tested exercises.
9. **Supplier assurance**: service dependency, access, data, update path, incident notification, continuity, exit/recovery and concentration risk.
10. **Cyber hygiene and role-based training** with a usable reporting path and lessons translated into controls.
11. **Secure configuration and change management**: hardened defaults, staged changes, review, rollback and post-change test.
12. **Data protection and cryptography** based on classification, key ownership, lifecycle and recovery—not merely “encryption enabled”.

## Danish NIS 2 control domains

For potentially covered entities, map the Defence Case to the current Danish guidance and sector authority. The ten minimum domains in the cross-sector guidance cover:

1. policies for risk analysis and information-system security;
2. incident handling and logging;
3. business continuity, backup, recovery, crisis management and redundancy;
4. supply-chain security;
5. security in acquisition, development and maintenance, including vulnerability handling/disclosure;
6. policies/procedures to assess effectiveness of cybersecurity measures;
7. basic cyber hygiene and cybersecurity training;
8. cryptography and encryption;
9. human-resources security, access control and asset management;
10. MFA/continuous authentication and secured communications, including emergency communications where relevant.

Do not infer NIS 2 applicability solely from size or sector name. Use the current Danish scope tool/guidance and the relevant sector authority.

## Control evidence examples

- configuration export or screenshot with date and scope;
- identity/access review record and sampled account results;
- restore-test record with achieved RTO/RPO;
- patch/exception ticket linked to asset and verified version;
- detection rule plus synthetic event and alert/triage evidence;
- incident/tabletop record with closed corrective actions;
- supplier contract/SLA plus exercised contact and recovery evidence;
- secure-build pipeline result, dependency/SBOM evidence or signed release control.

Evidence freshness matters. Attach a review trigger to evidence that can go stale.
