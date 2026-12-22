## Case 05 — Membership and customer account portal

**Minimum architecture hypothesis:** R3 with authenticated resource and tenant boundaries.

**Critical user journey:** Sign in; update own profile; access entitled documents; request deletion or export.

**Main failure and abuse routes:** Account takeover, insecure direct object reference, broken MFA recovery and lingering sessions.

**Minimum evidence-bearing controls:** Strong MFA; per-object server authorization; audit trail; session revocation; retention.

**Negative / recovery probe:** Switch an object ID to another member, revoke session, test queued export and authorized control..

**Maintenance and handover boundary:** Organization owns membership policy; operator and identity provider share documented duties.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
