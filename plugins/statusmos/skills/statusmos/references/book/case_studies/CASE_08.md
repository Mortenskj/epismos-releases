## Case 08 — Nonprofit donation platform

**Minimum architecture hypothesis:** R2/R3 payment provider and auditable records.

**Critical user journey:** Donate; receive verified receipt; reconcile refunds and statements.

**Main failure and abuse routes:** Duplicate charge, false receipt, insecure donor history and retention drift.

**Minimum evidence-bearing controls:** Use qualified payments; idempotent donation reference; ledger reconciliation; privacy and unsubscribe controls.

**Negative / recovery probe:** Replay provider webhook; expire payment session; confirm only one receipt is linked to captured charge..

**Maintenance and handover boundary:** Nonprofit owns accounting and donation policy; integrator owns synchronization controls.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
