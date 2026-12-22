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
