## Case 09 — Multi-tenant B2B SaaS application

**Minimum architecture hypothesis:** R3 with explicit tenant and resource enforcement.

**Critical user journey:** Each organization imports data, uses dashboard, exports only own records.

**Main failure and abuse routes:** Cross-tenant cache keys, background worker privileges, IDOR and shared storage URLs.

**Minimum evidence-bearing controls:** Server-derived tenant; tenant-bound queries and cache; worker context propagation; row-level policies where useful.

**Negative / recovery probe:** Seed overlapping IDs across two tenants; inspect API, export, search, logs and backup restore for leakage..

**Maintenance and handover boundary:** Platform operator owns isolation tests; each tenant owns its own data decisions.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
