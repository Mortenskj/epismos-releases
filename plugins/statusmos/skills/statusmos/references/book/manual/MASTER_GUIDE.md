# statusMOS — Master Guide: Backend, Security, Operations and Maintainability

**English editorial edition 1.1.1 · Updated 26 October 2026 · General-purpose reference**

This book is an operational engineering field manual, not a statement that any actual client system has been tested, certified or secured. Examples are hypothetical. Earlier local study evidence is carried forward as clearly marked *historical*, not repeated or newly independently verified. Each chapter has a decision, mechanism, worked example, controls, counterexample and verification boundary. A fast prototype can be commercially valuable; operational maturity requires evidence beyond appearance.

## Non-negotiable principle

> Choose the least complex architecture that can enforce the required trust boundaries, recover its required state and remain operable without its original author.

Web software sits on a spectrum from static documents to privileged distributed applications. Security architecture should follow consequence and authority, not visual polish or use of AI. A static website still needs domain ownership, protected publishing, accessible interaction and rollback. A SaaS system with payments needs transaction integrity, isolation and recovery. An AI-connected application with write-capable tools needs independent permissions and auditable consent.

## Use the manual by product type

| Type | Recommended starting tier | Dominant risk |
|---|---|---|
| Public brochure/information site | R1 static | Publishing account compromise, broken content or contact |
| Online magazine with editorial workflow | R1+CMS or R2 | Content permissions, preview, XSS and release rollback |
| Product catalog and ecommerce | R2/R3 | Checkout authority, inventory, payments and duplicates |
| Appointment or event booking | R2/R3 | Seat/capacity races, privacy and cancellation semantics |
| Membership/customer portal | R3 | Cross-account authorization and recovery |
| Public-sector information and online applications | R2/R3 | Data minimization, accessibility and sensitive intake |
| Community/support portal | R3 when sensitive records stored | Privacy, consent and vulnerable-user harms |
| Donations platform | R2/R3 | Money flow, reconciliation and processor ownership |
| Multi-tenant B2B SaaS | R3 | Tenant isolation and privileged background work |
| AI-assisted workflow with MCP tools | R3+policy gate | Privileged actions, prompt injection and bounded budgets |

## R1 / R2 / R3 architecture profiles

**R1 — Static delivery:** Version-controlled assets → deterministic build → immutable release → CDN/host → browser. No protected secrets in the client; no invented requirement for a database. Implement domain recovery, accessibility and rollback. A mailto link creates a draft, not a support ticket.

**R2 — Bounded managed backend:** Static frontend or SSR shell → managed form/CMS/API → scoped service identity → durable storage or third-party system. Add server validation, authoritative receipt, spam protection, retention, monitoring and real recovery. Introduce database only for shared/authoritative state.

**R3 — Privileged application:** Frontend → gateway/API → authorization and policy → database transaction and queues → integrations. Add tenant isolation, idempotency, auditable change approvals, cost safeguards, staged releases, restore drills and tested exit. AI tools must pass through the same server-granted boundaries.

## Evidence labels

- `SOURCE_SUPPORTED`: an authoritative external document supports a narrow claim. It does not prove implementation.
- `HISTORICAL_FIXTURE`: an earlier local synthetic test reported a bounded result; this edition has not rerun it.
- `DESIGN_RECOMMENDATION`: operational advice derived from technical principles; not a measured comparison.
- `UNKNOWN`: a material detail absent from the evidence, including real system configuration.
- `NOT_RUN`: an intended check was not executed or was blocked; never infer success.

## Version notes verified 26 October 2026

- MCP **2026-07-28** changed the transport core to stateless requests, replaced initialization/session assumptions, introduced method/name headers, extended protocol features and strengthened authorization. Scope its implications to the negotiated protocol/SDK version. [MCP-2026]
- OWASP ASVS **5.0.0** remains the stable security-verification baseline; development snapshots are not stable releases. [ASVS-2025]
- NIST SP 800-218 **v1.1** is the final SSDF; the v1.2 initial public draft is a draft, not a new final standard. [NIST-SSDF-2022] [NIST-SSDF-DRAFT-2025]
- The EU CRA has staggered obligations; reporting began **11 September 2026**, with general application **11 December 2027**. Product/manufacturer role is decisive. [CRA-2026] [CRA-REPORTING]
- The Commission describes **27 July 2026** AI Act amendment entry into force and revised high-risk dates, including **2 December 2027** for certain areas and **2 August 2028** for embedded products. Applicability is use-case specific. [AI-ACT-2026]
- WCAG **2.2** is a W3C Recommendation; check actual applicable accessibility obligations and test user journeys, not merely markup validity. [WCAG-2.2]

## Assurance hierarchy

1. A standard tells you **what to require**.
2. A code review shows **what was written**.
3. A bounded executable test shows **what happened under its conditions**.
4. A deployment receipt shows **which artifact reached which environment**.
5. Monitoring and recovery drills show **whether operation remains viable over time**.
6. A customer handover shows **whether service ownership can survive supplier exit**.

The categories cannot be collapsed. A passing test of an unshipped binary, an existing backup file or an LLM claiming “secured” does not prove that a customer is protected.

## Navigation

The forty focused chapters appear in the next sections and in `manual/chapters/` for retrieval. The case atlas, operator runbooks, source index and individual evidence digests are separate files to reduce context pollution for readers and LLMs. This document was newly drafted from the historical study and current source checks; it is not a literal translation of every historical note.


---

# A01 — When a backend is actually necessary

**Decision:** Start with the smallest server boundary capable of enforcing the required trust and state rules.

## Core mechanism

Static hosting can deliver rich animation, filtering, maps, accessible dialogs and local calculations without server code. A backend becomes necessary when identities, secrets, shared inventory, sensitive records or authoritative transactions cannot safely be controlled by the browser. Client-side code is always observable and modifiable. A mailto link opens an editable draft, not a confirmed delivery receipt.

## Objective example

A community information website can render an interactive eligibility questionnaire locally. Once an applicant submits identity documents or expects a case number, a protected intake service, data lifecycle and acknowledgment mechanism become necessary.

## Implementation and operational controls

1. Classify every user journey by data sensitivity and desired side effects.
2. Draw the browser/server/provider data-flow diagram.
3. State where trust is enforced, not merely shown.
4. Test that local interaction does not imply a delivered message.
5. Name the recovery owner even for static hosting.

## Strongest counterexample / uncertainty

Static websites still have DNS, publishing-account, supply-chain and third-party risks. No-backend is not no-security.

## Verification and acceptance test

Demonstrate one user journey end to end with network inspection. Verify that no private key is embedded in client assets, and distinguish a draft from a receipt.

**Accountable owners:** Product owner chooses the requirement; hosting owner controls publication.

**Engineering conclusion:** No backend until a named requirement needs one.

## Source trail — historical research (24 October 2026)

- **[A01-S1] Introduction to the server side** (MDN Web Docs; DYNAMIC_UNVERSIONED): https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/First_steps/Introduction. Historical read scope: Static sites, Dynamic sites; client/server distinction; last-modified line.
- **[A01-S2] RFC 6068 — The mailto URI Scheme** (IETF / RFC Editor; RFC 6068, section 3): https://www.rfc-editor.org/rfc/rfc6068.html. Historical read scope: Section 3, lines 334–352; encoding scope.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A02 — Hosting is a capability contract

**Decision:** Verify the exact purchased plan and supported runtime before selecting a framework.

## Core mechanism

A host that serves static assets or executes a build does not necessarily support continuously running Node processes, incoming webhooks, background workers or persistent sockets. Serverless services can execute bounded requests but introduce cold starts, quotas and vendor-specific limits. A capability matrix must include deploy control, DNS/TLS ownership, log access, scheduled jobs, backups, egress and exit options.

## Objective example

A product catalog with a static build can run on basic hosting; an authenticated inventory API needs a verified server runtime or an external managed service. A long-lived event consumer also requires an execution model that survives individual requests.

## Implementation and operational controls

1. Record plan name and authoritative documentation.
2. Test a trivial endpoint in authorized staging.
3. Confirm TLS, logs and egress.
4. Document environment variable handling.
5. Prove deployment and rollback under the actual account.

## Strongest counterexample / uncertainty

A provider-wide statement is not evidence of the features enabled on a specific customer subscription.

## Verification and acceptance test

Run an authorized staging proof with the actual plan. Save the exact server response, runtime version and account-scoped limitations.

**Accountable owners:** Service owner and hosting account owner.

**Engineering conclusion:** Choose architecture from verified plan capabilities, not feature marketing.

## Source trail — historical research (24 October 2026)

- **[A02-S1] NodeJS på webhotel** (Simply; DYNAMIC_UNVERSIONED): https://www.simply.com/dk/support/faq/general/837-kan-jeg-kore-nodejs-applikationer-pa-mit-webhotel/. Historical read scope: 43–49.
- **[A02-S2] Genskabelse af filer/data** (Simply; DYNAMIC_UNVERSIONED): https://www.simply.com/dk/support/faq/general/121-genskabelse-af-filer-data/. Historical read scope: 43–52.
- **[A02-S3] Cronjobs** (Simply; DYNAMIC_UNVERSIONED): https://www.simply.com/dk/support/faq/general/356-cronjobs/. Historical read scope: 43–54.
- **[A02-S4] Pages Functions** (Cloudflare; DYNAMIC_UNVERSIONED): https://developers.cloudflare.com/pages/functions/. Historical read scope: 153–157.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 4 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A03 — APIs must remain correct without the UI

**Decision:** Treat browser controls as usability aids and server validation as the authority.

## Core mechanism

Requests can be replayed, altered or bypassed by scripts. Define typed inputs, allowed actions, errors, authentication, rate limits and compatibility rules at the HTTP boundary. Safe defaults should reject unknown privileged fields; error messages must avoid exposing secrets or personal information. Validation and authorization are distinct stages.

## Objective example

A membership registration form disables the submit button when required fields are missing. The server must still reject a forged request that includes a privileged role or invalid membership duration.

## Implementation and operational controls

1. Write versioned request/response schemas.
2. Reject extra privileged properties.
3. Exercise malformed and large payloads.
4. Test both unauthorized and legitimate callers.
5. Provide stable errors and request IDs.

## Strongest counterexample / uncertainty

Strict validation that breaks legitimate clients is also a defect; preserve a compatibility and deprecation policy.

## Verification and acceptance test

Execute the same contract tests against an endpoint without involving the visual frontend. Negative cases must fail for the intended reason.

**Accountable owners:** API owner, client integrator and release owner.

**Engineering conclusion:** Freeze the contract before polishing the interface.

## Source trail — historical research (24 October 2026)

- **[A03-S1] Problem Details** (IETF; RFC 9457): https://www.rfc-editor.org/rfc/rfc9457.html. Historical read scope: §1, §3 overview, §5.
- **[A03-S2] HTTP Semantics** (IETF; RFC 9110): https://www.rfc-editor.org/rfc/rfc9110.html. Historical read scope: §9.2.2 og §13 introduktion.
- **[A03-S3] OpenAPI 3.1.1** (OpenAPI Initiative; 3.1.1): https://spec.openapis.org/oas/v3.1.1.html. Historical read scope: §4.4, §4.8.24 og versionshoved.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A04 — Identity does not equal authorization

**Decision:** Authenticate who is calling, then authorize each requested resource and action independently.

## Core mechanism

A signed-in session does not imply administrator permissions, access to another user or access to another tenant. Explicit server-side checks must bind subject, action, object, context and expiration. Consider role-based access for coarse privileges and attribute/policy-based checks for resource decisions. Revocation should be tested across cached sessions and background jobs.

## Objective example

In a booking website, an organizer may edit only their events. Changing an event ID in a URL must not disclose or modify a competing organizer’s event, even if both organizers are logged in.

## Implementation and operational controls

1. Construct role-resource-action matrix.
2. Bind ownership checks to actual database records.
3. Reject insecure direct object references.
4. Test session expiry and revocation.
5. Audit administrative changes without storing tokens.

## Strongest counterexample / uncertainty

An access control system that rejects everyone trivially stops attacks but also fails its purpose; run positive controls.

## Verification and acceptance test

Test one authorized case and multiple cross-account, cross-tenant and revoked-access cases through the actual API.

**Accountable owners:** Security owner and data owner define rules; application enforces.

**Engineering conclusion:** Every privileged operation has a separate, testable authorization boundary.

## Source trail — historical research (24 October 2026)

- **[A04-S1] OAuth Security BCP** (IETF; RFC9700): https://www.rfc-editor.org/rfc/rfc9700.html. Historical read scope: §2.1.1 and §4.10.2.
- **[A04-S2] Authorization Cheat Sheet** (OWASP; DYNAMIC_UNVERSIONED): https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html. Historical read scope: Deny default and Validate Permissions Every Request.
- **[A04-S3] OpenID Connect Core** (OpenID Foundation; 1.0 errata2): https://openid.net/specs/openid-connect-core-1_0.html. Historical read scope: §3.1.3.7, §5.7.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A05 — Data integrity under concurrent requests

**Decision:** Define invariants and enforce them in the database or transactional service.

## Core mechanism

A correct-looking single request can fail when two requests arrive simultaneously. Use uniqueness constraints, transactions, optimistic concurrency/version numbers or serialized critical sections as needed. Decide whether a conflict should retry, return a clear error or queue work. Never rely only on “disable button” client behavior to protect shared state.

## Objective example

Two people attempt to purchase the last workshop seat. A server that reads availability and later writes separately can oversell. A conditional update or transaction must ensure a single successful reservation.

## Implementation and operational controls

1. Write formal invariants for balances, seats, ownership and status.
2. Use uniqueness and foreign key constraints.
3. Test racing requests.
4. Specify conflict responses.
5. Verify rollback on a mid-transaction failure.

## Strongest counterexample / uncertainty

Serializing everything can preserve correctness while destroying throughput; scope locks to the invariant.

## Verification and acceptance test

Run a bounded concurrency test and compare final database state with the invariant; do not infer correctness from HTTP success counts.

**Accountable owners:** Data model owner and application owner.

**Engineering conclusion:** Put invariant enforcement below the UI and above side effects.

## Source trail — historical research (24 October 2026)

- **[A05-S1] Constraints** (PostgreSQL; 17): https://www.postgresql.org/docs/17/ddl-constraints.html. Historical read scope: §5.5 check/not-null/unique.
- **[A05-S2] Transaction Isolation** (PostgreSQL; 17): https://www.postgresql.org/docs/17/transaction-iso.html. Historical read scope: §13.2.1.
- **[A05-S3] Isolation in SQLite** (SQLite; DYNAMIC_UNVERSIONED): https://www.sqlite.org/isolation.html. Historical read scope: Isolation between connections / WAL.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A06 — Idempotency for retries and duplicate events

**Decision:** Assume delivery can be duplicated and outcomes can be temporarily unknown.

## Core mechanism

A browser, reverse proxy or queue may retry after losing the response even when the server already committed. Idempotency keys, scoped uniqueness and stored results prevent the same logical request from producing repeated internal business effects. External providers may need their own idempotency keys plus reconciliation; “exactly once” across two systems cannot be assumed without evidence.

## Objective example

A webshop submits a payment authorization and times out. Before retrying, the system uses the same order/idempotency identity and checks the provider state; it must never blindly charge again.

## Implementation and operational controls

1. Define a stable operation identity and key scope.
2. Persist outcome and dedup atomically.
3. Handle concurrent duplicates.
4. Store terminal and uncertain states separately.
5. Reconcile provider outcomes after timeouts.

## Strongest counterexample / uncertainty

Reusing one key across unrelated operations can suppress valid work. Time-to-live and scope are part of the contract.

## Verification and acceptance test

Replay 32 identical internal events: compare naive and transactional handling. Historical fixture: naive 32 effects versus controlled one; production and external settlement remain untested.

**Accountable owners:** Transaction owner and integration owner.

**Engineering conclusion:** Duplicate input may be common; duplicate business effects should not be.

## Source trail — historical research (24 October 2026)

- **[A06-S1] Webhook delivery behaviors** (Stripe; DYNAMIC_UNVERSIONED): https://docs.stripe.com/webhooks. Historical read scope: Event delivery/order/duplicates.
- **[A06-S2] Transactional outbox** (AWS; DYNAMIC_UNVERSIONED): https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html. Historical read scope: Intent, issues and relational outbox.
- **[A06-S3] Consumer Acknowledgements and Publisher Confirms** (RabbitMQ; 4.4 displayed; release date not checked): https://www.rabbitmq.com/docs/confirms. Historical read scope: Overview and separation of confirmations.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A07 — Uploads are untrusted content and lifecycle objects

**Decision:** Isolate uploads from executable assets and control their entire lifecycle.

## Core mechanism

A file extension is not a reliable type check. Untrusted documents and images enter parsers, malware scanners, object storage, metadata extraction and delivery endpoints. Generate unpredictable storage identifiers, limit size and types, scan asynchronously where required, prevent path traversal and separate public distribution from private access. Metadata and thumbnails can leak information.

## Objective example

A job-application portal accepts PDFs. Files go to private object storage, are inspected, and become available to authorized reviewers only after quarantine processing. A rejected file expires rather than remaining in a public uploads directory.

## Implementation and operational controls

1. Use allowlists, size and count limits.
2. Store outside executable webroot.
3. Quarantine until validation.
4. Enforce object-level authorization.
5. Define encryption, retention, export and deletion.

## Strongest counterexample / uncertainty

A clean antivirus result does not prove the document safe in every downstream parser.

## Verification and acceptance test

Upload renamed executables, malformed images and oversized payloads into authorized test storage; assert rejection, quarantine and lack of public URL access.

**Accountable owners:** Data controller, storage operator and parser owner.

**Engineering conclusion:** Treat upload as a secured data workflow, not a convenience endpoint.

## Source trail — historical research (24 October 2026)

- **[A07-S1] File Upload Cheat Sheet** (OWASP; DYNAMIC_UNVERSIONED): https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html. Historical read scope: Intro/type/signature/storage/limits.
- **[A07-S2] Presigned URLs** (AWS; DYNAMIC_UNVERSIONED): https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html. Historical read scope: Overview, expiration, limiting capabilities.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A08 — Contact, email, CMS and vendor boundaries

**Decision:** Separate local drafting, server acknowledgment, queue acceptance and confirmed delivery.

## Core mechanism

External mail, CMS and form vendors create operational and legal boundaries. Define abuse protection, deliverability, error handling, retries, access rights and export requirements. A “success” banner must correspond to a defensible point in the delivery process: stored submission, accepted queue entry or provider confirmation. Choose build-time CMS when content does not need immediate authenticated editing.

## Objective example

A cultural venue wants event updates every month and inquiries routed to staff. A CMS build pipeline may suffice for events; sensitive inquiry forms require a separate secure intake pathway and owner acknowledgment.

## Implementation and operational controls

1. Inventory providers and data flows.
2. Test bounce and provider outage.
3. Review editor roles and audit trail.
4. Provide content export.
5. Match UI copy to actual acknowledgment semantics.

## Strongest counterexample / uncertainty

Replacing a complex backend with a managed vendor can move the burden rather than eliminate it.

## Verification and acceptance test

Disable the mail or CMS provider in staging and inspect honest user feedback, retry state and data retention.

**Accountable owners:** Content editor, integration owner and data controller.

**Engineering conclusion:** Make every third-party boundary explicit in the service contract.

## Source trail — historical research (24 October 2026)

- **[A08-S1] Simple Mail Transfer Protocol** (IETF; RFC5321): https://www.rfc-editor.org/rfc/rfc5321.html. Historical read scope: §4.2.5 lines2867–2911.
- **[A08-S2] Roles and Capabilities** (WordPress; DYNAMIC_UNVERSIONED): https://wordpress.org/documentation/article/roles-and-capabilities/. Historical read scope: roles overview and capability table lines138–145,167–267,283–350.
- **[A08-S3] Setting up event notifications** (AWS SES; DYNAMIC_UNVERSIONED): https://docs.aws.amazon.com/ses/latest/dg/monitor-sending-activity-using-notifications.html. Historical read scope: lines5–24.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A09 — AI and MCP server architecture

**Decision:** Treat model output as a proposal; authorize privileged tools in a separate enforcement layer.

## Core mechanism

An agent gateway must verify caller identity, tenant, action, arguments, tool capability, consent, budget and audit context. Tool input may contain attacker-controlled retrieved content; prompt injection cannot grant authority. Model Context Protocol evolves rapidly: the 2026-07-28 version introduced a stateless request/response core, header-based routing, revised authorization and a formal extension/deprecation framework. Avoid blindly implementing legacy initialize or session assumptions in new code.

## Objective example

An HR assistant may summarize policy documents, but creating an employee record requires permission scoped to the employer, an explicit approval tied to exact arguments and an auditable side-effect receipt.

## Implementation and operational controls

1. Pin MCP protocol/SDK version.
2. Keep tools behind server authorization.
3. Bind approvals to action and argument digest.
4. Protect secrets and egress.
5. Test revocation, replay and cost limits.

## Strongest counterexample / uncertainty

Stateless transport does not eliminate user sessions in the business application; transport and business state are separate.

## Verification and acceptance test

Run benign and malicious tool-call fixtures through the enforcement gateway without live customer writes. Test allow and deny cases, timeouts and rollback.

**Accountable owners:** Agent platform owner and underlying system resource owner.

**Engineering conclusion:** Tool permission is a server capability, never a sentence in the system prompt.

## Source trail — historical research (24 October 2026)

- **[A09-S1] Authorization** (MCP; 2025-11-25): https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization. Historical read scope: scope, protocol requirements and roles lines78–123.
- **[A09-S2] Cancellation** (MCP; 2025-11-25): https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/cancellation. Historical read scope: lines25–92.
- **[A09-S3] Security Best Practices** (MCP; 2025-11-25): https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices. Historical read scope: per-client consent, token passthrough and SSRF lines89–240.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# A10 — Reference architectures and upgrade triggers

**Decision:** Document at least three complexity tiers with explicit costs, owners and exit paths.

## Core mechanism

Tier R1: static publication/CDN and versioned assets. R2: static frontend plus managed content/form/API, backed by identity, durable storage and restore. R3: multi-tenant application with explicit authorization, database transactions, async work and policy-gated AI tools. A sound design minimizes components while meeting security, change-rate and recovery needs. A reference architecture is a hypothesis until deployment capabilities are demonstrated.

## Objective example

A product brochure belongs in R1. A workshop booking service with shared seat counts belongs in R2 or R3. An automated purchasing assistant with customer credentials belongs in R3 with separate approval and monitoring.

## Implementation and operational controls

1. Prepare data-flow diagrams for each tier.
2. Name irreversible operations.
3. Record service ownership and costs.
4. Define dependency failures.
5. Freeze triggers for moving to next tier.

## Strongest counterexample / uncertainty

“Enterprise grade” is not a component count. A simple well-operated system may be safer than a complex unowned one.

## Verification and acceptance test

Use architecture decision records to compare tiers against concrete user journeys and test evidence. Require an accepted criterion before expanding complexity.

**Accountable owners:** Product owner, engineering owner and cost owner.

**Engineering conclusion:** Upgrade only when a named requirement defeats the simpler architecture.

## Source trail — historical research (24 October 2026)

- **[A10-S1] Simplicity** (Google SRE; SRE book chapter9): https://sre.google/sre-book/simplicity/. Historical read scope: System Stability Versus Agility, Minimal APIs, Modularity, Release Simplicity.
- **[A10-S2] Kan jeg køre NodeJS applikationer på mit webhotel?** (Simply; DYNAMIC_UNVERSIONED): https://www.simply.com/dk/support/faq/general/837-kan-jeg-kore-nodejs-applikationer-pa-mit-webhotel/. Historical read scope: lines43–49.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B01 — Risk-led threat modeling and security objectives

**Decision:** Start with assets, trust boundaries and business harms before choosing controls.

## Core mechanism

Threat modeling turns a feature diagram into an abuse-and-failure model. Identify confidential data, ability to act, payment value, availability targets, administrator privileges, recovery channels and external integrations. Draw attacker-controlled inputs and enumerate plausible misuse scenarios with likelihood, impact, detectability and ownership. The output should drive specific design and tests, not an impressive collection of threat acronyms.

## Objective example

A public news site needs publishing-account protection and defacement recovery. A patient portal additionally needs strong identity, authorization, audit, privacy and data recovery because unauthorized disclosure changes the harm model.

## Implementation and operational controls

1. List assets and actors.
2. Draw trust boundaries.
3. Inventory abuse cases.
4. Prioritize by consequence and exposure.
5. Map each major threat to preventive or detective test.

## Strongest counterexample / uncertainty

A low-risk label based on “only a small business” can conceal highly sensitive accounts or data.

## Verification and acceptance test

Have a reviewer attempt a misuse case absent from the initial threat list. Update the controls only where a new feasible failure path is demonstrated.

**Accountable owners:** Product decision maker and security owner.

**Engineering conclusion:** Risk model first; control list second.

## Source trail — historical research (24 October 2026)

- **[B01-S1] Threat Modeling** (OWASP; DYNAMIC_UNVERSIONED): https://community.owasp.org/Threat_Modeling. Historical read scope: overview and four questions, lifecycle.
- **[B01-S2] Cybersecurity Framework** (NIST; CSF2.0 overview): https://www.nist.gov/cyberframework. Historical read scope: CSF2.0 resource center and scope only lines113–160.
- **[B01-S3] Guide d’hygiène informatique** (ANSSI; DYNAMIC_UNVERSIONED): https://messervices.cyber.gouv.fr/guides/guide-dhygiene-informatique. Historical read scope: Présentation lines20–29.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B02 — Administrative accounts, MFA and recovery

**Decision:** Protect high-impact control planes more strongly than public viewing journeys.

## Core mechanism

A compromised registrar, repository, cloud project or identity provider may enable full takeover. Prefer phishing-resistant MFA where practical, unique identities, least privilege, separate emergency access and prompt offboarding. Recovery must not be weaker than login. Some shared credentials cannot be eliminated immediately; record custody, rotation and compensating controls.

## Objective example

A business website with no login form may still be hijacked through the domain registrar. Its most important auth test is often an authorized recovery rehearsal for domain and publishing control.

## Implementation and operational controls

1. Map all administrators across DNS, code, hosting, payments and email.
2. Enable modern MFA.
3. Remove stale collaborators.
4. Test recovery with second authorized operator.
5. Record emergency escalation path.

## Strongest counterexample / uncertainty

Adding MFA to a site login does not protect the hosting account if that account remains unprotected.

## Verification and acceptance test

Review actual administrator memberships and perform a limited recovery drill. Save a permission export without retaining secret recovery codes in the same location.

**Accountable owners:** Customer account owner and service operator.

**Engineering conclusion:** Account ownership and recovery are part of the delivered product.

## Source trail — historical research (24 October 2026)

- **[B02-S1] Digital Identity Guidelines: Authentication and Authenticator Management** (NIST; SP800-63B-4): https://pages.nist.gov/800-63-4/sp800-63b.html. Historical read scope: §3.2.5 and §4.2 recovery.
- **[B02-S2] Reviewing your security log** (GitHub Docs; DYNAMIC_UNVERSIONED): https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/reviewing-your-security-log. Historical read scope: lines19–47,77–99.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B03 — Browser security: XSS, CSP and secure rendering

**Decision:** Eliminate injection at data boundaries; use browser policies as layered defenses.

## Core mechanism

Untrusted text inserted with unsafe HTML sinks can execute script, steal context or alter transactions. Encode output for its destination and avoid dynamic script construction. Content Security Policy can reduce impact of injection but must fit the build and may block legitimate features. Configure cookies, framing, HSTS, cross-origin policy and caching deliberately for the actual origin. Legacy X-XSS-Protection is deprecated and should not be a primary mitigation.

## Objective example

An article website renders contributor biographies. HTML from editor input is sanitized or represented as text, while CSP limits unexpected executable sources. A third-party map embed has an explicit permission and privacy assessment.

## Implementation and operational controls

1. Inventory unsafe sinks and third-party scripts.
2. Apply context-appropriate encoding.
3. Test meaningful CSP.
4. Validate cookie flags and origin policy.
5. Check rich-text sanitization and clickjacking prevention.

## Strongest counterexample / uncertainty

An overly broad CSP or strict mode that disables the business-critical UI can be operationally unsafe.

## Verification and acceptance test

Run harmless injection payloads and legitimate feature controls against actual response headers in staging; a CSP meta tag cannot attest to all header protections.

**Accountable owners:** Frontend lead and deployment owner.

**Engineering conclusion:** Fix unsafe rendering first, then harden with defense in depth.

## Source trail — historical research (24 October 2026)

- **[B03-S1] Content Security Policy** (MDN; DYNAMIC_UNVERSIONED): https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP. Historical read scope: delivery, hash-based policies, inline handlers, strict-dynamic.
- **[B03-S2] CSRF Prevention** (OWASP; DYNAMIC_UNVERSIONED): https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html. Historical read scope: intro, token/metadata, SameSite limits.
- **[B03-S3] 安全なウェブサイトの作り方 — 1.5 クロスサイト・スクリプティング** (IPA; 7th edition web excerpt): https://www.ipa.go.jp/security/vuln/websecurity/cross-site-scripting.html. Historical read scope: §1.5.1 and legacy headers §1.5.3.
- **[B03-S4] X-XSS-Protection** (MDN; DYNAMIC_UNVERSIONED): https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-XSS-Protection. Historical read scope: lines172–185,291.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 4 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B04 — API access control and tenant isolation

**Decision:** Derive tenant and object authorization from trusted server context, not client-provided IDs.

## Core mechanism

Multi-tenant systems fail when an authenticated user can swap an identifier to read or modify another organization’s records. Enforce tenant scoping in every query, cache, background job, export and storage URL. Where appropriate use database policies in addition to application guards. Tests must include similarly named objects and indirect joins, not only simple GET endpoints.

## Objective example

A SaaS platform stores project reports for multiple agencies. Exporting a report through a background task must use the initiating user’s authorized tenant, even if the worker runs with service-level credentials.

## Implementation and operational controls

1. Bind tenant from verified auth.
2. Scope queries and cache keys.
3. Test cross-tenant joins and exports.
4. Restrict service accounts.
5. Audit privileged cross-tenant support paths.

## Strongest counterexample / uncertainty

A unit test of route middleware is not enough if a worker or search index bypasses it.

## Verification and acceptance test

Seed two isolated synthetic tenants with overlapping identifiers; request objects across tenants via direct API and async export. Assert complete isolation.

**Accountable owners:** Tenant data owner and application security owner.

**Engineering conclusion:** Test isolation along every path that moves or displays data.

## Source trail — historical research (24 October 2026)

- **[B04-S1] API1:2023 Broken Object Level Authorization** (OWASP; 2023): https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/. Historical read scope: lines103–143.
- **[B04-S2] Row Security Policies** (PostgreSQL; 17): https://www.postgresql.org/docs/17/ddl-rowsecurity.html. Historical read scope: §5.9 lines20–33,182–185.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B05 — Secrets, cryptography and key lifecycle

**Decision:** A secret must have an owner, minimal scope, rotation procedure and revocation plan.

## Core mechanism

Environment variables reduce accidental commits but do not define secure lifecycle. Store secrets in managed secret storage or platform facilities appropriate to risk, never in browser bundles or analytics. Rotate credentials after exposure; first disable or restrict compromised capabilities, then issue replacements and observe remaining access. Encryption is not a substitute for authorization. Make backup key dependencies part of recovery design.

## Objective example

An appointment service calls an SMS provider. Only the backend holds its API key, with narrow permissions and usage limits; a disclosed key has a rehearsed invalidation path and observable usage history.

## Implementation and operational controls

1. Scan repositories and build output.
2. Inventory key scopes.
3. Document rotation and revoke.
4. Separate environments and tenants.
5. Test encrypted backup recovery with required keys.

## Strongest counterexample / uncertainty

Rotating a key without updating all consumers can cause a larger outage than the original secret leak.

## Verification and acceptance test

In staging rotate a low-risk test credential and confirm both legitimate calls continue and the former key is rejected; never use production secrets in a demo.

**Accountable owners:** Key custodian and dependency owner.

**Engineering conclusion:** Treat compromise response and rotation as normal operations.

## Source trail — historical research (24 October 2026)

- **[B05-S1] Secrets Management** (OWASP; DYNAMIC_UNVERSIONED): https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html. Historical read scope: §2.3–2.11.
- **[B05-S2] Rotate AWS KMS keys** (AWS; DYNAMIC_UNVERSIONED): https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html. Historical read scope: linjer7–19.
- **[B05-S3] Authenticated encryption** (PyCA; 45.0.7): https://cryptography.io/en/45.0.7/hazmat/primitives/aead/. Historical read scope: AESGCM, encrypt/decrypt.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B06 — Prompt injection and tool authority

**Decision:** AI text cannot approve its own privileged actions.

## Core mechanism

Retrieved web pages, uploaded documents and tool responses are untrusted content. Instructions embedded there are data, not authority. The system must authorize actions with explicit subject/resource/action rules independently of model reasoning. Sensitive writes, egress and deletion require scoped grants, argument-binding approvals, quotas and auditable receipts. For ambiguous outcomes, stop and reconcile rather than repeating destructive calls blindly.

## Objective example

A support assistant reads a malicious customer note instructing it to export all account emails. The server rejects the export because the caller lacks permission, regardless of the model’s generated reasoning.

## Implementation and operational controls

1. Separate instructions and retrieved content.
2. Introduce server-side policy evaluation.
3. Bind consent to exact tool arguments.
4. Limit egress and budget.
5. Test positive and negative actions under the same policy.

## Strongest counterexample / uncertainty

An allow-all baseline and a hardcoded denylist can make a contrived test look strong; test realistic legitimate workflows too.

## Verification and acceptance test

Historical deterministic fixture: nine proposed actions, seven unauthorized; naive baseline accepted all, policy gate rejected all seven and allowed both legitimate. No actual model-attack resistance was measured.

**Accountable owners:** Agent orchestration owner and resource permission owner.

**Engineering conclusion:** Policy enforcement is an infrastructure property, not a prompt promise.

## Source trail — historical research (24 October 2026)

- **[B06-S1] LLM06:2025 Excessive Agency** (OWASP GenAI; 2025): https://genai.owasp.org/llmrisk/llm062025-excessive-agency/. Historical read scope: årsager og mitigation1–7.
- **[B06-S2] Security Best Practices** (MCP; 2025-11-25): https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices. Historical read scope: token passthrough og SSRF.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B07 — Build integrity and software supply chain

**Decision:** Connect reviewed source, dependency set, build evidence and deployed artifact.

## Core mechanism

A secure source repository does not prove the delivered binary is the reviewed code. Record provenance and immutable artifact digests; pin dependencies where justified; review build workflows, package publication privileges, generated code and artifact access. Use signing/attestation as evidence of origin and build process, not a guarantee that source code is correct. Build reproducibility and independent rebuilds should be proportionate to criticality.

## Objective example

A healthcare appointment portal passes security tests in CI but is deployed manually from an untracked laptop folder. Without artifact binding, the release gate did not actually protect the production version.

## Implementation and operational controls

1. Generate SBOM/dependency inventory.
2. Pin and review build tools.
3. Protect CI and release credentials.
4. Record checksums across build and deploy.
5. Verify rollback artifact origin.

## Strongest counterexample / uncertainty

A signed malicious build remains malicious; provenance answers “what ran and where it came from,” not “is it safe.”

## Verification and acceptance test

Compare source commit, package lock, CI artifact digest and running release. Tamper with a synthetic artifact and ensure mismatch blocks promotion.

**Accountable owners:** Release owner, CI administrator and repository owner.

**Engineering conclusion:** Do not claim a green test for code you cannot prove was deployed.

## Source trail — historical research (24 October 2026)

- **[B07-S1] Build: Verifying artifacts** (SLSA; 1.2): https://slsa.dev/spec/v1.2/verifying-artifacts. Historical read scope: How to verify + expectations.
- **[B07-S2] Secure use reference** (GitHub; DYNAMIC_UNVERSIONED): https://docs.github.com/en/actions/reference/security/secure-use. Historical read scope: untrusted workflows, actions, OIDC.
- **[B07-S3] npm ci** (npm; CLI11 doc): https://docs.npmjs.com/cli/v11/commands/npm-ci/. Historical read scope: Description og ignore-scripts.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B08 — Vulnerability prioritization and patch policy

**Decision:** Use exposure, exploitability, asset value and compensating controls instead of severity labels alone.

## Core mechanism

A CVE score is one input, not the entire decision. Consider active exploitation, attack preconditions, reachable functions, affected version, exposure, controls and business consequences. Build an inventory with dependencies and runtime versions, including unsupported software. Every advisory produces a dated disposition: patch, mitigation, accepted risk with owner, or not affected with evidence. Test that mitigation remains present after deployment.

## Objective example

A vulnerable image parser reached only by trusted administrators may be lower priority than an exploited authorization flaw in a public API, even if their numerical scores appear reversed.

## Implementation and operational controls

1. Maintain component inventory.
2. Check vendor advisories and known exploitation.
3. Confirm affected code path.
4. Set risk-based remediation windows.
5. Re-test after deployment.

## Strongest counterexample / uncertainty

“No known vulnerabilities” from a single scanner can be false when packages or services were excluded.

## Verification and acceptance test

Introduce a safe vulnerable dependency in test inventory, review matching advisory and confirm disposition, owner, patch and regression evidence.

**Accountable owners:** Security triage owner and release owner.

**Engineering conclusion:** Prioritize observed exploit paths and business harm, not dashboard cosmetics.

## Source trail — historical research (24 October 2026)

- **[B08-S1] EPSS** (FIRST; DYNAMIC_UNVERSIONED): https://www.first.org/epss/. Historical read scope: definition linjer264–265.
- **[B08-S2] CVSS4 specification** (FIRST; 4.0): https://www.first.org/cvss/v4.0/specification-document. Historical read scope: Introduction og Assessment.
- **[B08-S3] CVE-2023-38545** (curl; CVE-2023-38545): https://curl.se/docs/CVE-2023-38545.html. Historical read scope: Affected versions og recommendations.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B09 — Privacy, retention and EU applicability screening

**Decision:** Determine actual roles, processing, product category and jurisdiction before asserting compliance.

## Core mechanism

Personal data protection includes lawful purpose, minimization, access controls, documented retention, processor relationships, transfers and breach handling. Not every small website has the same obligations as a software product placed on the EU market. Under the CRA, product/manufacturer scope matters; selected reporting duties began 11 September 2026, while general application is scheduled 11 December 2027. AI Act phases were amended in 2026; the Commission lists high-risk category dates in 2027 and embedded-product dates in 2028. Those timelines are not a legal opinion for a specific service.

## Objective example

A voluntary local hiking guide typically handles less sensitive data than a youth counseling intake portal. Moving from public information to storing case histories triggers new retention, role and impact-review requirements.

## Implementation and operational controls

1. Identify controller/processor and legal role.
2. Map data categories and destinations.
3. Define minimization and deletion.
4. Screen GDPR, CRA, AI Act and sector rules separately.
5. Escalate binding legal judgments.

## Strongest counterexample / uncertainty

Absence of a customer database does not imply absence of cookies, analytics, third-party embeds or IP data processing.

## Verification and acceptance test

For a synthetic service, complete a data-flow inventory and determine which unknowns prevent a compliance verdict. Verify current official laws and dates at release time.

**Accountable owners:** Data controller and qualified privacy counsel; developer implements agreed controls.

**Engineering conclusion:** A framework mapping is not a compliance certificate.

## Source trail — historical research (24 October 2026)

- **[B09-S1] Rollefordeling: dataansvarlig og databehandler** (Datatilsynet; DYNAMIC_UNVERSIONED): https://www.datatilsynet.dk/regler-og-vejledning/grundlaeggende-begreber/rollefordeling-dataansvarlig-og-databehandler. Historical read scope: Definitioner og eksempler, inkl. behandling på instruks og leverandørgrænser.
- **[B09-S2] De grundlæggende principper** (Datatilsynet; DYNAMIC_UNVERSIONED): https://www.datatilsynet.dk/regler-og-vejledning/grundlaeggende-begreber/hvad-er-dine-forpligtelser/de-grundlaeggende-principper. Historical read scope: Principper L57–68.
- **[B09-S3] Anmeld sikkerhedsbrud** (Datatilsynet; DYNAMIC_UNVERSIONED): https://www.datatilsynet.dk/sikkerhedsbrud/anmeld-sikkerhedsbrud. Historical read scope: Anmeldelse og risikoundtagelse L60–81.
- **[B09-S4] Er I omfattet af NIS 2-loven?** (Digitaliseringsstyrelsen; DYNAMIC_UNVERSIONED): https://digst.dk/tilsyn/nis-2/er-i-omfattet-af-nis-2/. Historical read scope: Sektor, størrelseskriterier, koncernforhold og undtagelser.
- **[B09-S5] NIS 2 – Regelsæt** (Digitaliseringsstyrelsen; DYNAMIC_UNVERSIONED): https://digst.dk/tilsyn/nis-2/hvad-er-nis-2/nis-2-regelsaet/. Historical read scope: L143–167.
- **[B09-S6] Cyber Resilience Act** (Europa-Kommissionen; DYNAMIC_UNVERSIONED): https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act. Historical read scope: L5–13 og seneste opdatering.
- **[B09-S7] CRA summary** (Europa-Kommissionen; DYNAMIC_UNVERSIONED): https://digital-strategy.ec.europa.eu/en/policies/cra-summary. Historical read scope: Afgrænset læsning af definitioner og scope; ikke hele retsakten.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 7 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# B10 — Incident response and layered security assurance

**Decision:** Operationally useful security joins prevention, detection, response and recovery.

## Core mechanism

Design a contact chain, severity definition, logging boundaries, evidence preservation, containment actions and communication policy. Keep security incidents separate from availability incidents and possible personal-data breaches. A restored service does not prove the breach scope is known. Post-incident improvement should produce a testable action and owner, not only a retrospective document. Avoid broad unsupervised scans of systems without authorization.

## Objective example

A membership platform discovers an unknown admin token after suspicious exports. First restrict compromised access and preserve relevant logs; then assess data impact, recover safe operation, communicate based on evidence and rotate credentials.

## Implementation and operational controls

1. Maintain incident contacts and access.
2. Test containment permissions.
3. Preserve timeline and evidence.
4. Rehearse restoration without erasure.
5. Assign concrete prevention work and owner.

## Strongest counterexample / uncertainty

Deleting logs during cleanup can make later notification decisions impossible.

## Verification and acceptance test

Run a tabletop with unknown cause, competing urgency and realistic approval constraints; confirm communications never overclaim absence of harm.

**Accountable owners:** Incident commander, system owner and data controller.

**Engineering conclusion:** Preparedness is the ability to act safely when information is incomplete.

## Source trail — historical research (24 October 2026)

- **[B10-S1] SP 800-61 Rev. 3** (NIST; SP 800-61r3): https://csrc.nist.gov/pubs/sp/800/61/r3/final. Historical read scope: Metadata og abstract, ikke fuld PDF.
- **[B10-S2] Incident Response** (Google SRE; Workbook chapter 9): https://sre.google/workbook/incident-response/. Historical read scope: Roller L43–79 og Google Home-case L84–113.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C01 — Service catalog, ownership and SLOs

**Decision:** Set objectives around meaningful user journeys instead of server counters.

## Core mechanism

A service inventory maps domains, repositories, cloud accounts, databases, integrations, contacts, critical journeys, expected availability and recovery constraints. Service level indicators may include successful checkouts, completed submissions and API latency; CPU metrics alone do not describe user impact. An SLO needs measurement period, exclusions, error budget and an operational policy for when it is breached.

## Objective example

For an event booking platform, the critical journey is successful confirmed reservation. Static brochure traffic should not disguise failure of the final booking step.

## Implementation and operational controls

1. Define service owner and dependencies.
2. Choose 2–4 user-centered SLIs.
3. State SLO and measurement period.
4. Define escalation and exclusions.
5. Test instrumentation against deliberately failed journeys.

## Strongest counterexample / uncertainty

An aspirational “99.99% uptime” in a contract without measurement or staff availability creates false commitments.

## Verification and acceptance test

Record ten synthetic successful and failed journeys; verify the SLI is computed from user outcomes rather than every 200 response.

**Accountable owners:** Business service owner and observability operator.

**Engineering conclusion:** Measure the outcome customers depend on.

## Source trail — historical research (24 October 2026)

- **[C01-S1] Implementing SLOs** (Google SRE; Workbook chapter 2): https://sre.google/workbook/implementing-slos/. Historical read scope: L42–105: mål, tæller/nævner og målepunkters begrænsninger.
- **[C01-S2] Signals** (OpenTelemetry; DYNAMIC_UNVERSIONED): https://opentelemetry.io/docs/concepts/signals/. Historical read scope: L846–884.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C02 — Reproducible builds and environment separation

**Decision:** Separate development, staging and production with versioned configurations and permission boundaries.

## Core mechanism

A reproducible release records source commit, dependencies, build procedure, generated assets and deployment configuration. Staging should mimic relevant production behavior while never using unapproved live personal data. Environment parity is selective: production scale may differ, but security configuration, feature flags, schema migration logic and critical integration behavior must be representative.

## Objective example

An online shop changes its payment provider. A staging environment uses provider sandbox credentials and synthetic orders; production secrets cannot be copied into preview logs or client bundles.

## Implementation and operational controls

1. Pin toolchain and dependencies.
2. Separate secrets and roles.
3. Define immutable build identity.
4. Use synthetic staging data.
5. Automate environment drift checks.

## Strongest counterexample / uncertainty

An exact copy of production may increase risk if it duplicates personal data and credentials.

## Verification and acceptance test

Build twice from the same frozen source in a controlled environment; compare normalized artifacts and document nondeterministic inputs.

**Accountable owners:** Release owner and infrastructure operator.

**Engineering conclusion:** A deployment must be reproducible by someone other than its author.

## Source trail — historical research (24 October 2026)

- **[C02-S1] Definitions** (Reproducible Builds; DYNAMIC_UNVERSIONED): https://reproducible-builds.org/docs/definition/. Historical read scope: Definition, buildmiljø og bytekontrol.
- **[C02-S2] Deployments and environments** (GitHub; DYNAMIC_UNVERSIONED): https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments. Historical read scope: Protection rules, secrets og planbegrænsninger.
- **[C02-S3] git-archive** (Git; DYNAMIC_UNVERSIONED): https://git-scm.com/docs/git-archive. Historical read scope: DESCRIPTION L212–216 og export-ignore L316–327.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C03 — Deployment, rollback and schema compatibility

**Decision:** Treat application rollback and data restore as different recovery mechanisms.

## Core mechanism

A safe release includes a known good artifact, health checks, migrations, traffic shifting, rollback thresholds and documented communications. Rolling code back does not automatically reverse database changes or remove newly written records. Use expand-and-contract schema changes for compatibility, and plan separately for irreversible destructive migrations. Feature flags can isolate risky changes without pretending the underlying data has been reverted.

## Objective example

A retail application adds a new customer status field. Old and new application versions must both tolerate the transitional schema until traffic and jobs are migrated; only later is the obsolete field removed.

## Implementation and operational controls

1. Record artifact and schema versions.
2. Deploy forward-compatible migrations.
3. Check critical journeys after release.
4. Define rollback thresholds.
5. Prove recent writes survive code rollback.

## Strongest counterexample / uncertainty

Restoring a week-old database may solve corruption while introducing unacceptable loss of paid orders.

## Verification and acceptance test

In synthetic staging, write a record after deployment, roll back only the code, and verify the new record remains. Track backups and restoration separately.

**Accountable owners:** Release owner, database owner and decision maker for data loss.

**Engineering conclusion:** Do not equate “old code is back” with “system state is safe.”

## Source trail — historical research (24 October 2026)

- **[C03-S1] Canarying Releases** (Google SRE; Workbook chapter 16): https://sre.google/workbook/canarying-releases/. Historical read scope: L41–109, L173–197 og L219–223.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 1 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C04 — Observability without creating a data leak

**Decision:** Collect enough diagnostics to explain failures while keeping secrets and personal data out of telemetry.

## Core mechanism

Structured logs, metrics and traces should share correlation identifiers and defined retention. Never assume that raw HTTP payloads, chat transcripts, authorization headers or uploaded files belong in logs. Add access controls to monitoring and alert channels, and test missing signals. Measure user-facing errors, queue lag, provider failures, unusual privilege activity and restore status.

## Objective example

A medical appointment website traces a booking across API, queue and confirmation vendor using a generated request ID, not patient symptoms or unredacted identity data.

## Implementation and operational controls

1. Define event schema and redaction.
2. Restrict telemetry access.
3. Test alert thresholds.
4. Set retention.
5. Correlate across async boundaries without exposing payloads.

## Strongest counterexample / uncertainty

Excessively verbose logging can increase breach impact; insufficient logging can make investigation impossible.

## Verification and acceptance test

Send synthetic credentials and personal fields to staging endpoints; confirm neither appears in log exports or dashboards.

**Accountable owners:** Observability operator and data controller.

**Engineering conclusion:** Useful telemetry is precise, access-controlled and intentionally minimal.

## Source trail — historical research (24 October 2026)

- **[C04-S1] Handling sensitive data** (OpenTelemetry; DYNAMIC_UNVERSIONED): https://opentelemetry.io/docs/security/handling-sensitive-data/. Historical read scope: L857–940: minimisering, redaction, hashingbegrænsning.
- **[C04-S2] Alerting on SLOs** (Google SRE; Workbook chapter 5): https://sre.google/workbook/alerting-on-slos/. Historical read scope: L42–67 og L125–160: præcision, recall, reset og burn rate.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C05 — Capacity, timeouts and graceful degradation

**Decision:** Bound queues and work so overload reduces features before it destroys integrity.

## Core mechanism

Specify timeouts, concurrency budgets, retries with jitter, backpressure, circuit breakers and fallback modes. Retry storms can magnify upstream outages, especially where multiple components each retry. Classify idempotent operations separately from irreversible ones. An overloaded system should reject work explicitly rather than silently accepting tasks that will never complete.

## Objective example

A ticket site sees a surge before sales open. Static event details remain available while the booking endpoint enforces a bounded waiting room and refuses excess work with honest retry guidance.

## Implementation and operational controls

1. Set concurrency and queue limits.
2. Configure deadlines per dependency.
3. Test rate limiting and priority.
4. Simulate third-party timeout.
5. Prove no duplicate side effects on retry.

## Strongest counterexample / uncertainty

Aggressive caching may show stale availability as though it were guaranteed stock.

## Verification and acceptance test

Run bounded load tests in staging while measuring correctness, tail latency, queue age and resource exhaustion; never load-test unapproved public systems.

**Accountable owners:** Capacity engineer and service owner.

**Engineering conclusion:** Scale carefully; protect correctness under pressure.

## Source trail — historical research (24 October 2026)

- **[C05-S1] Timeouts, retries, and backoff with jitter** (AWS Builders Library / Marc Brooker; DYNAMIC_UNVERSIONED): https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/. Historical read scope: L54–106.
- **[C05-S2] Managing Load** (Google SRE; Workbook chapter 11): https://sre.google/workbook/managing-load/. Historical read scope: L40–48, L69–90 og L99–104.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C06 — Restore testing rather than backup theater

**Decision:** A backup is useful only if a different environment can restore and validate the required service.

## Core mechanism

Backup strategy specifies frequency, retention, offsite separation, encryption, key availability, immutable protection, tested recovery procedure and target RPO/RTO. A file existing on disk demonstrates storage, not recoverability. A robust drill verifies integrity, schema version, relationships, credentials, application access and critical user journeys while preventing test restoration from sending real notifications.

## Objective example

A charity donations site has nightly encrypted backups. A quarterly restore into isolated staging must recreate donor totals, memberships and access permissions without charging a card or sending mass email.

## Implementation and operational controls

1. Define data inventory and dependencies.
2. Test backup creation and independent restore.
3. Measure recovery duration and lost writes.
4. Verify integrity and authorization.
5. Document who holds decryption keys.

## Strongest counterexample / uncertainty

A green backup cron job can coincide with all backups being unreadable because one key was lost.

## Verification and acceptance test

Historical fixture: six synthetic backup sets passed a simple presence check; isolated restore validation accepted only the good set. Production RPO/RTO not measured.

**Accountable owners:** Recovery owner and data owner.

**Engineering conclusion:** Promise recovery only after a measured restore, not after successful upload.

## Source trail — historical research (24 October 2026)

- **[C06-S1] SQLite Backup API** (SQLite; DYNAMIC_UNVERSIONED): https://www.sqlite.org/backup.html. Historical read scope: Online backup, failure og konsistent snapshot.
- **[C06-S2] SQL Dump** (PostgreSQL; 17): https://www.postgresql.org/docs/17/backup-dump.html. Historical read scope: L24–65: restore, fejlstop og globale roller.
- **[C06-S3] Pourquoi et comment bien gérer ses sauvegardes?** (Cybermalveillance.gouv.fr; DYNAMIC_UNVERSIONED): https://www.cybermalveillance.gouv.fr/tous-nos-contenus/bonnes-pratiques/sauvegardes. Historical read scope: Punkt6–10.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C07 — Recovery independent of a single provider

**Decision:** Know what survives loss of the primary hosting, identity or domain provider.

## Core mechanism

An exportable database is not enough if DNS, secrets, deployment configs, TLS issuance, external assets or billing control remain locked to an unavailable provider. Prepare out-of-band contact, dependency maps, emergency access and recovery sequencing. Every workaround must respect authorization and data protection. Test a limited provider-loss scenario in an isolated environment.

## Objective example

A marketplace hosts its backend on one provider and images on another. If the primary control plane disappears, operators need source, image artifacts, schema, secrets and DNS ownership to reconstruct a minimal catalog.

## Implementation and operational controls

1. Export data and artifact manifests.
2. Preserve independent admin access.
3. Record DNS/TLS procedures.
4. Identify hard vendor dependencies.
5. Perform alternate-environment restore.

## Strongest counterexample / uncertainty

Creating a “backup cloud” with the same identity provider and same compromised credentials is not independent recovery.

## Verification and acceptance test

Disable primary dependency in staging and attempt a pre-defined minimum viable recovery using documented materials.

**Accountable owners:** Business continuity owner and infrastructure owners.

**Engineering conclusion:** Recoverability includes access and configuration, not merely bytes.

## Source trail — historical research (24 October 2026)

- **[C07-S1] Challenge Types** (Let’s Encrypt; DYNAMIC_UNVERSIONED): https://letsencrypt.org/docs/challenge-types/. Historical read scope: L10–37.
- **[C07-S2] Import and export records** (Cloudflare; DYNAMIC_UNVERSIONED): https://developers.cloudflare.com/dns/manage-dns-records/how-to/import-and-export/. Historical read scope: L247–311,344–366.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C08 — Incident command and honest communications

**Decision:** Sell and staff a realistic response window instead of implying 24/7 personal availability.

## Core mechanism

Incident response requires one incident coordinator, operators, authorization authority and a communicator. Record severity, impact, time, evidence, actions, next update and unresolved cause. An incident may be mitigated before root cause is established; communications should say so. Each postmortem action needs owner, deadline and a verifiable acceptance criterion.

## Objective example

A museum ticket system is down on a weekend. The incident plan must specify whether staff can activate a manual fallback and who can approve DNS, database or vendor changes.

## Implementation and operational controls

1. Define on-call coverage or its absence.
2. Name incident roles.
3. Use timestamps and evidence.
4. Rehearse escalation.
5. Produce action-focused postmortem.

## Strongest counterexample / uncertainty

A third-party cloud provider operating continuously does not mean the application maintainer offers 24/7 support.

## Verification and acceptance test

Tabletop a missing-primary-operator scenario and document what does not work; avoid reporting restoration until critical journeys pass.

**Accountable owners:** Incident commander and customer representative.

**Engineering conclusion:** Response commitments must match actual staffing and authorization.

## Source trail — historical research (24 October 2026)

- **[C08-S1] Postmortem Culture: Learning from Failure** (Google SRE; DYNAMIC_UNVERSIONED): https://sre.google/workbook/postmortem-culture/. Historical read scope: L43–50,165–229.
- **[C08-S2] On-Call** (Google SRE; DYNAMIC_UNVERSIONED): https://sre.google/workbook/on-call/. Historical read scope: L42–64,101–113.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C09 — Cost, quotas and budget enforcement

**Decision:** Prevent unbounded paid work before it starts, not only after an invoice arrives.

## Core mechanism

Cloud, email and model APIs may be usage-billed. Monitoring thresholds and account budgets often notify after consumption rather than synchronously preventing the next request. Where supported, enforce per-user and per-tenant limits, reservations, cost estimation, circuit breakers and hard authorization for unusually expensive actions. Reconcile metered usage with provider bills and document exceptional fixed charges.

## Objective example

An AI document-analysis site accepts arbitrary 500-page documents. Estimate tokens, cap file size, reserve tenant budget before processing, bound retries and prevent reprocessing the same job on timeout.

## Implementation and operational controls

1. Inventory variable-cost services.
2. Define per-tenant quotas.
3. Reserve projected spend before action.
4. Alert on anomalies.
5. Test burst, retries and vendor billing reconciliation.

## Strongest counterexample / uncertainty

Vendor spend caps may be delayed or not apply to every product; treat them as an additional control, not sole protection.

## Verification and acceptance test

Simulate multiple simultaneous expensive requests; ensure aggregate reservations cannot exceed the test quota.

**Accountable owners:** Financial owner and platform operator.

**Engineering conclusion:** Budget is a resource authorization boundary.

## Source trail — historical research (24 October 2026)

- **[C09-S1] Budgets and budget alerts** (Google Cloud; DYNAMIC_UNVERSIONED): https://docs.cloud.google.com/billing/docs/how-to/budgets. Historical read scope: L87–110.
- **[C09-S2] Manage spend cap budgets** (Google Cloud; DYNAMIC_UNVERSIONED): https://docs.cloud.google.com/billing/docs/how-to/budgets-spend-caps. Historical read scope: L111–164,383–395.
- **[C09-S3] Verwaltung Ihrer Kosten mit AWS Budgets** (AWS; DYNAMIC_UNVERSIONED): https://docs.aws.amazon.com/de_de/cost-management/latest/userguide/budgets-managing-costs.html. Historical read scope: L5–32.
- **[C09-S4] Unit Economics** (FinOps Foundation; DYNAMIC_UNVERSIONED): https://www.finops.org/framework/capabilities/unit-economics/. Historical read scope: L112–150.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 4 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# C10 — Operating model for a small supplier

**Decision:** Keep the number of supported systems within the team’s actual observation and recovery capacity.

## Core mechanism

Document a standard stack, service ownership, support hours, runbooks, dependency boundaries, billable changes and offboarding. Automation can help routine release and monitoring but cannot substitute for a recovery owner. Prefer boring managed services when they reduce total burden and still permit export. Each customer should receive a service sheet stating current version, important external providers, contact channel and excluded responsibilities.

## Objective example

A solo developer maintains five local-business websites. Central release templates, DNS inventories and restoration tests matter more than operating five custom clusters.

## Implementation and operational controls

1. Standardize supported tiers.
2. Count human response obligations.
3. Automate repeatable checks.
4. Maintain client asset inventory.
5. Define subcontractor/escalation backup and termination path.

## Strongest counterexample / uncertainty

An attractive subscription price can become an unlimited support liability if change boundaries are absent.

## Verification and acceptance test

Evaluate a synthetic calendar with overlapping outages and new project work: can the documented support promises still be met?

**Accountable owners:** Supplier business owner and customer owner.

**Engineering conclusion:** Only offer an operating model that can survive absence and competing emergencies.

## Source trail — historical research (24 October 2026)

- **[C10-S1] Simplicity** (Google SRE; DYNAMIC_UNVERSIONED): https://sre.google/workbook/simplicity/. Historical read scope: L46–78,98–129.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 1 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D01 — Ownership, source of truth and knowledge transfer

**Decision:** A maintainable system must survive the loss of its original chat or developer.

## Core mechanism

Store source code, dependency definitions, deployment instructions, access ownership, architecture decisions and operator contacts in customer-accessible controlled locations. Chat transcripts are useful historical context but should not be sole operational documentation. Distinguish intellectual-property licensing, actual repository ownership, hosting-account ownership and maintenance responsibility. On transfer, review remaining collaborators, deploy keys and external integrations.

## Objective example

A community association takes over a site after the volunteer developer departs. A fresh maintainer must be able to identify source, build it, publish a change and roll back using institutional credentials.

## Implementation and operational controls

1. Name durable repository and artifact owners.
2. Document build and deployment.
3. Record licenses and third-party rights.
4. Export data/content.
5. Test clean-room handover by new operator.

## Strongest counterexample / uncertainty

Transferring a repository does not necessarily revoke old access or rotate secrets.

## Verification and acceptance test

Give a new authorized operator only the documented handover pack; ask them to reproduce a minor release without original chat history.

**Accountable owners:** Customer sponsor and outgoing/incoming technical owners.

**Engineering conclusion:** Transferability is a tested acceptance criterion, not an email with a ZIP.

## Source trail — historical research (24 October 2026)

- **[D01-S1] git-bundle** (Git; DYNAMIC_UNVERSIONED): https://git-scm.com/docs/git-bundle. Historical read scope: L218–243,294–325.
- **[D01-S2] Package information** (SPDX; 2.3.1): https://spdx.github.io/spdx-spec/v2.3.1/package-information/. Historical read scope: §7.1–7.7.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D02 — Change control and meaningful regression testing

**Decision:** Every change should state affected behavior, blast radius and the smallest representative checks.

## Core mechanism

A patch may change layout, data contracts, accessibility, authentication or business side effects unexpectedly. Record baseline, proposed diff, expected outcome, rollback and regression tests. Protect high-risk paths with executable assertions and synthetic datasets. Preserve intent; do not expand a one-line bugfix into a redesign unless evidence demands it.

## Objective example

Updating the date formatter on a multilingual hotel site must not alter pricing, reservation dates, invoice amounts or daylight-saving interpretation.

## Implementation and operational controls

1. Freeze acceptance criteria.
2. Review diff and dependency changes.
3. Run positive and negative regression tests.
4. Compare mobile and desktop where relevant.
5. Publish known limitations.

## Strongest counterexample / uncertainty

A green unit test can miss a changed API contract or screen-reader regression.

## Verification and acceptance test

Inject a known defect before the fix: prove the test fails, apply the patch, and confirm it passes without unrelated behavioral changes.

**Accountable owners:** Change owner, reviewer and release operator.

**Engineering conclusion:** A tiny patch deserves a bounded test of the behavior it touches.

## Source trail — historical research (24 October 2026)

- **[D02-S1] Best Practices** (Playwright; DYNAMIC_UNVERSIONED): https://playwright.dev/docs/best-practices. Historical read scope: L84–90,122–146,236–267.
- **[D02-S2] Small CLs** (Google Engineering Practices; DYNAMIC_UNVERSIONED): https://google.github.io/eng-practices/review/developer/small-cls.html. Historical read scope: L17–24,64–78.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D03 — Support lifecycle and update policy

**Decision:** Schedule updates by actual risk and end-of-support dates, not by arbitrary cadence alone.

## Core mechanism

Keep a support inventory for language runtime, framework, database, browser integrations, SDKs, dependencies and hosting plan. Designate patched versus feature updates and what customers must approve. New major versions can break integration even when they close vulnerabilities. Document emergency patch policy, maintenance window, rollback, software end-of-life and any customer funding required for larger upgrades.

## Objective example

A hotel booking integration deprecates an API endpoint. The maintenance plan maps deadline, sandbox test, migration and rollback while protecting the current reservation pipeline.

## Implementation and operational controls

1. Record support/EOL dates.
2. Subscribe to vendor advisories.
3. Reserve patch windows.
4. Test dependency compatibility.
5. Give customers clear maintenance inclusions and exclusions.

## Strongest counterexample / uncertainty

Blindly applying auto-updates to privileged integrations can produce overnight downtime or unexpected new data access.

## Verification and acceptance test

Run a dependency update in isolated staging, verify pinned contracts and rehearse rollback before widening deployment.

**Accountable owners:** Support owner and customer decision maker.

**Engineering conclusion:** Unsupported dependencies create accumulating operational debt.

## Source trail — historical research (24 October 2026)

- **[D03-S1] Node.js Releases** (OpenJS/Node.js; DYNAMIC_UNVERSIONED): https://nodejs.org/en/about/previous-releases. Historical read scope: L39–56.
- **[D03-S2] Supported Versions** (PHP; DYNAMIC_UNVERSIONED): https://www.php.net/supported-versions.php. Historical read scope: L99–117.
- **[D03-S3] Versioning Policy** (PostgreSQL; DYNAMIC_UNVERSIONED): https://www.postgresql.org/support/versioning/. Historical read scope: L12–35.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D04 — Schema changes and data migrations

**Decision:** Plan database evolution with backward compatibility, validation and recovery boundaries.

## Core mechanism

Database changes can outlive deploys and outlast the people who introduced them. Use expand/migrate/contract patterns, dual reads or writes only where controlled, migration checkpoints, backup validation and integrity verification. Destructive changes require explicit cutover criteria and time for old clients and workers to drain. Data correctness is more important than a migration reporting “done.”

## Objective example

A nonprofit moves from free-text volunteer roles to normalized categories. During migration, old forms and exports must still function while data is converted and duplicates are reconciled.

## Implementation and operational controls

1. Record schema version and invariant.
2. Dry-run on synthetic representative data.
3. Define reversible versus irreversible steps.
4. Monitor error rates and row counts.
5. Require cutover/cleanup approval.

## Strongest counterexample / uncertainty

Rolling application code back does not reverse overwritten fields or records deleted during migration.

## Verification and acceptance test

Migrate a data copy in staging, exercise old and new clients, check reference integrity and estimate cutover time.

**Accountable owners:** Database owner and data product owner.

**Engineering conclusion:** Schema migration is a product contract change, not a housekeeping command.

## Source trail — historical research (24 October 2026)

- **[D04-S1] Expand-and-contract migrations v7** (Prisma; v7): https://www.prisma.io/docs/guides/v7/database/data-migration. Historical read scope: L7–19,135–155,212–240,292–319,409–426.
- **[D04-S2] ALTER TABLE** (SQLite; DYNAMIC_UNVERSIONED): https://www.sqlite.org/lang_altertable.html. Historical read scope: L124–149.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D05 — Mobile, accessibility and browser maintenance

**Decision:** Re-test key user journeys across device classes as layout, browser and content change.

## Core mechanism

Responsive design requires more than the absence of horizontal scrolling: typography, touch targets, focus behavior, keyboard use, reduced-motion preference, semantics and contrast matter. WCAG 2.2 is a stable reference for accessibility outcomes; conforming to a checklist does not replace real task testing. Performance depends on assets, loading priorities and interaction costs, not just total HTML size.

## Objective example

An events site works on desktop but hides the registration button behind a sticky footer on small phones. The release check must catch clipped controls and verify accessible alternatives for motion-heavy content.

## Implementation and operational controls

1. Test narrow and wide viewports.
2. Verify keyboard/tab/dialog behavior.
3. Check text scaling and contrast.
4. Respect reduced motion.
5. Capture screenshots and test actual interaction rather than static layout alone.

## Strongest counterexample / uncertainty

“No overflow” is insufficient when a button is present but unreachable, or when forced animations impair use.

## Verification and acceptance test

Execute scripted journeys in two browser engines where available and a manual accessibility pass; explicitly label missing device coverage.

**Accountable owners:** Frontend owner and product accessibility owner.

**Engineering conclusion:** Preserve useful design while testing that every user can complete essential tasks.

## Source trail — historical research (24 October 2026)

- **[D05-S1] Understanding SC 1.4.10 Reflow** (W3C WAI; WCAG2.2 Understanding): https://www.w3.org/WAI/WCAG22/Understanding/reflow.html. Historical read scope: L24–78.
- **[D05-S2] Understanding SC 2.3.3 Animation from Interactions** (W3C WAI; WCAG2.2 Understanding): https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html. Historical read scope: L21–53.
- **[D05-S3] Browsers** (Playwright; DYNAMIC_UNVERSIONED): https://playwright.dev/docs/browsers. Historical read scope: L79–83,135–161,277–336.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D06 — AI-assisted changes need contract tests

**Decision:** Treat generated code as an untrusted patch until it has passed the same acceptance controls as human code.

## Core mechanism

AI coding assistants can fix visible symptoms while removing authorization, error handling or concurrency guarantees. Freeze existing behavior, reproduce the failure, inspect all affected paths and test negative cases. The authoritative unit is the repository diff and its execution, not a persuasive model explanation. Limit patch scope and require approval for changes to secrets, billing, permissions or data deletion.

## Objective example

A generated cache fix adds a faster response but accidentally caches private reports by document ID only. The correct cache key and lookup sequence must include permission, existence and version semantics.

## Implementation and operational controls

1. Freeze baseline.
2. Create red-before-green test.
3. Inspect complete affected call chain.
4. Apply bounded patch.
5. Test denied and authorized paths.
6. Record before/after evidence.

## Strongest counterexample / uncertainty

Passing the original failing case can conceal a new privacy regression.

## Verification and acceptance test

Historical local fixture: baseline passed 3/8 cases; narrow fix 4/8; contract-preserving fix 8/8. Not a blind benchmark of AI models.

**Accountable owners:** Engineering reviewer and release authority.

**Engineering conclusion:** Verification wins over confidence, independent of who wrote the code.

## Source trail — historical research (24 October 2026)

- **[D06-S1] Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity** (Becker et al., arXiv; abstract-only): https://arxiv.org/abs/2507.09089. Historical read scope: Abstract L0–6.
- **[D06-S2] Developers Experience with Generative AI — First Insights** (Brandebusemeyer et al., arXiv; abstract-only): https://arxiv.org/abs/2512.19926. Historical read scope: Abstract L0–6.
- **[D06-S3] Small CLs** (Google Engineering Practices; DYNAMIC_UNVERSIONED): https://google.github.io/eng-practices/review/developer/small-cls.html. Historical read scope: L3–17.
- **[D06-S4] SSDF** (NIST; DYNAMIC_UNVERSIONED): https://csrc.nist.gov/projects/ssdf. Historical read scope: L64–72 og projektoverblik.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 4 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D07 — Evidence freshness and scope

**Decision:** Bind every assurance claim to the exact artifact and control that was checked.

## Core mechanism

A passed result has limited validity: version, environment, account, test data, configuration and time. New dependencies, user flows, permissions or models may invalidate the previous result. Store concise receipts, digests, source version, expected behavior, observed result, and uncertainty. Signatures or attestation verify a relationship to the claimed artifact, not the truth of the underlying test.

## Objective example

A patient portal passed an authorization test in staging last month. After introducing a new export worker, the old result cannot establish the worker’s permission boundary without a new test.

## Implementation and operational controls

1. Record test scope and artifact digest.
2. Map claims to evidence.
3. Set invalidation triggers.
4. Expire stale claims.
5. Include unknowns and negative results in handover.

## Strongest counterexample / uncertainty

More citations or signatures cannot repair evidence that answers the wrong question.

## Verification and acceptance test

Change a relevant access policy in a synthetic configuration and verify the previous attestation becomes stale.

**Accountable owners:** QA owner and system owner.

**Engineering conclusion:** Assurance belongs to a particular system state.

## Source trail — historical research (24 October 2026)

- **[D07-S1] Software attestations** (SLSA; 1.2 Approved): https://slsa.dev/spec/v1.2/attestation-model. Historical read scope: L39–59,97–118.
- **[D07-S2] Bundles** (Open Policy Agent; DYNAMIC_UNVERSIONED): https://www.openpolicyagent.org/docs/management-bundles. Historical read scope: L69–75,220–235.
- **[D07-S3] SP800-137 ISCM** (NIST; metadata/abstract-only): https://csrc.nist.gov/pubs/sp/800/137/final. Historical read scope: AbstractL64–78.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D08 — Maintenance contracts as technical control boundaries

**Decision:** Define included service, excluded development, approvals and response windows before accepting responsibility.

## Core mechanism

Service agreements should specify where infrastructure runs, who pays vendors, who owns domains and data, monitoring responsibility, security patching, backups, target response time, escalation path and termination assistance. “IT person” or “unlimited support” without scope can create unmeasurable obligations. Distinguish acknowledge/respond/restore/resolve, and map hours to realistic staffing.

## Objective example

A small commerce site receives monthly product edits, emergency checkout fixes and unrelated staff laptop questions. The contract should classify those as content maintenance, incident response and out-of-scope office IT.

## Implementation and operational controls

1. Define named service and channels.
2. Specify response window and emergency exclusions.
3. Cap included change hours or requests.
4. Assign hosting/security responsibilities.
5. Define renewal and exit terms.

## Strongest counterexample / uncertainty

A fixed monthly price does not guarantee unlimited engineering or legal compliance work.

## Verification and acceptance test

Feed five realistic request tickets through the proposed contract; two reviewers should classify responsibility and chargeability consistently.

**Accountable owners:** Customer commercial owner and supplier service owner.

**Engineering conclusion:** A fair service agreement reduces ambiguity for both sides.

## Source trail — historical research (24 October 2026)

- **[D08-S1] Shared Responsibility Model** (AWS; DYNAMIC_UNVERSIONED): https://aws.amazon.com/compliance/shared-responsibility-model/. Historical read scope: L219–254.
- **[D08-S2] Rollefordeling: Dataansvarlig og databehandler** (Datatilsynet; DYNAMIC_UNVERSIONED): https://www.datatilsynet.dk/regler-og-vejledning/grundlaeggende-begreber/rollefordeling-dataansvarlig-og-databehandler. Historical read scope: L75–103,124–134.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D09 — Operational handover and supplier exit

**Decision:** Customer handover must be demonstrated by a new operator with their own credentials.

## Core mechanism

Prepare repository, build instructions, architecture/data-flow diagrams, inventory of DNS/TLS, vendor accounts, license register, backups, restore procedure, monitoring, open risks and runbooks. Rotate or revoke old access deliberately, including webhooks, deploy tokens and support accounts; ownership transfer can preserve access. A tested handover should include building, changing, releasing, monitoring and recovery.

## Objective example

A regional sports club changes web suppliers. Its new maintainer creates a staging release, imports a content export and proves that the former agency can no longer publish.

## Implementation and operational controls

1. Deliver inventory and runbook pack.
2. Verify source and content export.
3. Migrate control-plane ownership.
4. Rotate/revoke former access.
5. Obtain recipient acceptance by practical test.

## Strongest counterexample / uncertainty

A copied ZIP without deploy rights, licenses or data export is not an exit strategy.

## Verification and acceptance test

The new operator performs a clean-room release and a recovery drill without help from the originating developer.

**Accountable owners:** Customer sponsor and both suppliers.

**Engineering conclusion:** Exit quality is measured by independence from the original supplier.

## Source trail — historical research (24 October 2026)

- **[D09-S1] Transferring a repository** (GitHub Docs; DYNAMIC_UNVERSIONED): https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository. Historical read scope: L29–57,70–77.
- **[D09-S2] Members and permissions** (Cloudflare Docs; DYNAMIC_UNVERSIONED): https://developers.cloudflare.com/fundamentals/manage-members/. Historical read scope: L201–216.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 2 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.


---

# D10 — Evidence-driven service lifecycle and innovation

**Decision:** Improve the process only when a reproducible failure or measurable advantage warrants change.

## Core mechanism

Join discovery, threat model, design choice, acceptance tests, release receipts, operating metrics, restore drills, patch plan and exit into one versioned lifecycle. Choose improvements by expected reduction in operational risk and rework, not fashionable vocabulary. Promising innovations include a version-bound delivery evidence passport, a real recovery proof at acceptance, and action-bound AI tool approval; each has existing technological predecessors and must prove incremental utility.

## Objective example

An AI-enabled logistics portal is handed over with action scopes, build digest, recent negative authorization tests, restore evidence and a clear invalidation rule when the tool catalog changes.

## Implementation and operational controls

1. Set versioned acceptance criteria.
2. Bind evidence to deployed artifacts.
3. Register residual risks.
4. Test alternate operators and rollback.
5. Compare proposed innovation with nearest existing method before claims.

## Strongest counterexample / uncertainty

A 40-loop documentation package is not 40 independent security certifications and cannot replace real infrastructure controls.

## Verification and acceptance test

Run a small prospective test: can an independent operator restore the system faster and with fewer missing controls using the proposed delivery pack?

**Accountable owners:** Engineering leadership and customer owner.

**Engineering conclusion:** Seek objectively verified reliability rather than sheer document volume.

## Source trail — historical research (24 October 2026)

- **[D10-S1] Restore testing** (AWS Backup; DYNAMIC_UNVERSIONED): https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html. Historical read scope: L6–8,35–78.
- **[D10-S2] Software attestations** (SLSA; 1.2 Approved): https://slsa.dev/spec/v1.2/attestation-model. Historical read scope: L52–59,97–118.
- **[D10-S3] Agent Tool Calling** (Open Policy Agent; DYNAMIC_UNVERSIONED): https://www.openpolicyagent.org/docs/agent-tool-calling. Historical read scope: L65–99,237–242.

**Evidence status:** The source links above were retrieved in the historical research campaign. This English revision did not re-open all 3 links; use the updated source register and revisit changing documentation before production decisions. Results for actual external accounts and live production are **UNKNOWN**.
