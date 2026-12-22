## Case 03 — Online product catalog and ecommerce checkout

**Minimum architecture hypothesis:** R2/R3 with separate payment processor and transactional order state.

**Critical user journey:** Filter inventory; authorize price and tax; reserve stock; pay once; handle refund.

**Main failure and abuse routes:** Trusting browser price, duplicated payment, stale stock and third-party webhook replay.

**Minimum evidence-bearing controls:** Server-authoritative prices; inventory transactions; idempotency; provider reconciliation; customer privacy.

**Negative / recovery probe:** Race two last-item checkouts; drop payment callback and retry; no duplicate charge or oversell..

**Maintenance and handover boundary:** Merchant owns refunds and disclosures; operator owns checkout correctness and tested reconciliation.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
