## Case 04 — Appointment and event booking website

**Minimum architecture hypothesis:** R2/R3 authoritative slots and cancellation rules.

**Critical user journey:** Browse slots; book; receive receipt; reschedule; cancel.

**Main failure and abuse routes:** Double booking, timezone/DST bugs, delayed confirmations and capacity oversell.

**Minimum evidence-bearing controls:** Uniqueness and transactional seat allocation; timezone normalization; honest booking status; duplicate protection.

**Negative / recovery probe:** Submit two bookings for one slot; simulate a delayed SMS provider; verify database confirmation separate from SMS..

**Maintenance and handover boundary:** Venue owns published capacity and cancellation terms; operator owns booking API and recovery.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
