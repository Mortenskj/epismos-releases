# Case Atlas — Ten Objective Website / Web-App Archetypes

All cases are **hypothetical design fixtures**, not descriptions of live organizations, clients or deployments. Architecture tiers are starting hypotheses. Real requirements, jurisdiction, contractual obligations and provider capability may require a different tier. Each fixture includes a deliberate failure probe that is safer to perform in authorized staging than on a public service.

**Assessment lens:** What must the user achieve? What must be trusted? What could fail? What control prevents or detects that failure? Who can restore it and transfer ownership?

## Case 01 — Public brochure and information site

**Minimum architecture hypothesis:** R1 static publishing and browser-side local behavior.

**Critical user journey:** Read mission, navigate, use local interaction, contact team through an honestly labeled external channel.

**Main failure and abuse routes:** Domain registrar, publishing tokens, external script embeds and false submission confirmation.

**Minimum evidence-bearing controls:** Protected administrator account; immutable release and rollback; accessibility check; content/contact verification.

**Negative / recovery probe:** Poison the contact address or expire the domain/TLS certificate in an authorized simulation; a user must see an accurate state..

**Maintenance and handover boundary:** Customer owns domain and content; supplier provides source, publish guide, asset rights and one rollback rehearsal.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 02 — Editorial magazine with content management

**Minimum architecture hypothesis:** R1 static generation with controlled CMS, or R2 if live editing is required.

**Critical user journey:** Editor drafts; reviewer approves; readers consume; archives remain link-stable.

**Main failure and abuse routes:** Editor/admin role boundaries, stored XSS, media uploads and SEO migrations.

**Minimum evidence-bearing controls:** Content permissions; staged preview; sanitization; asset scanning; build versioning; export.

**Negative / recovery probe:** Inject safe markup into a draft, attempt publication with viewer credentials and restore an earlier revision..

**Maintenance and handover boundary:** Newsroom owns content policy and images; maintainers own CMS upgrades, backups and roles.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 03 — Online product catalog and ecommerce checkout

**Minimum architecture hypothesis:** R2/R3 with separate payment processor and transactional order state.

**Critical user journey:** Filter inventory; authorize price and tax; reserve stock; pay once; handle refund.

**Main failure and abuse routes:** Trusting browser price, duplicated payment, stale stock and third-party webhook replay.

**Minimum evidence-bearing controls:** Server-authoritative prices; inventory transactions; idempotency; provider reconciliation; customer privacy.

**Negative / recovery probe:** Race two last-item checkouts; drop payment callback and retry; no duplicate charge or oversell..

**Maintenance and handover boundary:** Merchant owns refunds and disclosures; operator owns checkout correctness and tested reconciliation.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 04 — Appointment and event booking website

**Minimum architecture hypothesis:** R2/R3 authoritative slots and cancellation rules.

**Critical user journey:** Browse slots; book; receive receipt; reschedule; cancel.

**Main failure and abuse routes:** Double booking, timezone/DST bugs, delayed confirmations and capacity oversell.

**Minimum evidence-bearing controls:** Uniqueness and transactional seat allocation; timezone normalization; honest booking status; duplicate protection.

**Negative / recovery probe:** Submit two bookings for one slot; simulate a delayed SMS provider; verify database confirmation separate from SMS..

**Maintenance and handover boundary:** Venue owns published capacity and cancellation terms; operator owns booking API and recovery.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 05 — Membership and customer account portal

**Minimum architecture hypothesis:** R3 with authenticated resource and tenant boundaries.

**Critical user journey:** Sign in; update own profile; access entitled documents; request deletion or export.

**Main failure and abuse routes:** Account takeover, insecure direct object reference, broken MFA recovery and lingering sessions.

**Minimum evidence-bearing controls:** Strong MFA; per-object server authorization; audit trail; session revocation; retention.

**Negative / recovery probe:** Switch an object ID to another member, revoke session, test queued export and authorized control..

**Maintenance and handover boundary:** Organization owns membership policy; operator and identity provider share documented duties.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 06 — Public-service information with application intake

**Minimum architecture hypothesis:** R1 information, R3 for sensitive case intake.

**Critical user journey:** Read public requirements; start application; attach evidence; receive case number.

**Main failure and abuse routes:** Confusing local draft with received application; sensitive attachments in logs; legal handling risk.

**Minimum evidence-bearing controls:** Separate public explanation from secure intake; file quarantine; purpose-specific retention; accessibility; confirmed receipt.

**Negative / recovery probe:** Kill the intake provider mid-submit: a case number must not appear unless durable acceptance occurred..

**Maintenance and handover boundary:** Public organization holds substantive legal authority; developer implements specified technical controls.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 07 — Youth/community support service website

**Minimum architecture hypothesis:** R1 public service directory; R3 only for protected intake.

**Critical user journey:** Find trusted information; contact support; avoid unnecessary disclosure.

**Main failure and abuse routes:** Coercive collection, sensitive youth records, third-party trackers, misleading crisis pathways.

**Minimum evidence-bearing controls:** Minimal public analytics; plain-language next steps; trauma-aware UX; restricted case access if intake exists.

**Negative / recovery probe:** Test privacy of search and contact; simulate misdelivery; evaluate with authorized representative users..

**Maintenance and handover boundary:** Service provider owns safeguarding and professional advice; developer does not substitute for trained staff.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 08 — Nonprofit donation platform

**Minimum architecture hypothesis:** R2/R3 payment provider and auditable records.

**Critical user journey:** Donate; receive verified receipt; reconcile refunds and statements.

**Main failure and abuse routes:** Duplicate charge, false receipt, insecure donor history and retention drift.

**Minimum evidence-bearing controls:** Use qualified payments; idempotent donation reference; ledger reconciliation; privacy and unsubscribe controls.

**Negative / recovery probe:** Replay provider webhook; expire payment session; confirm only one receipt is linked to captured charge..

**Maintenance and handover boundary:** Nonprofit owns accounting and donation policy; integrator owns synchronization controls.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 09 — Multi-tenant B2B SaaS application

**Minimum architecture hypothesis:** R3 with explicit tenant and resource enforcement.

**Critical user journey:** Each organization imports data, uses dashboard, exports only own records.

**Main failure and abuse routes:** Cross-tenant cache keys, background worker privileges, IDOR and shared storage URLs.

**Minimum evidence-bearing controls:** Server-derived tenant; tenant-bound queries and cache; worker context propagation; row-level policies where useful.

**Negative / recovery probe:** Seed overlapping IDs across two tenants; inspect API, export, search, logs and backup restore for leakage..

**Maintenance and handover boundary:** Platform operator owns isolation tests; each tenant owns its own data decisions.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.

## Case 10 — AI agent with MCP-connected tools

**Minimum architecture hypothesis:** R3 policy gateway + explicit approval, budgets, audit and version-pinned MCP.

**Critical user journey:** Read data; suggest action; obtain scoped consent; call tool; reconcile uncertain side effect.

**Main failure and abuse routes:** Prompt injection, excessive tool rights, cross-account actions, bill shock and replay.

**Minimum evidence-bearing controls:** Independent tool authorization; argument-bound approval; constrained egress; token/cost reservations; signed or digest-bound receipts.

**Negative / recovery probe:** Feed malicious retrieved text and legitimate requests to the same policy; unauthorized writes denied without losing normal reads..

**Maintenance and handover boundary:** Resource system owner grants privileges; agent builder enforces boundaries and checks MCP protocol compatibility.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
