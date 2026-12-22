## Case 06 — Public-service information with application intake

**Minimum architecture hypothesis:** R1 information, R3 for sensitive case intake.

**Critical user journey:** Read public requirements; start application; attach evidence; receive case number.

**Main failure and abuse routes:** Confusing local draft with received application; sensitive attachments in logs; legal handling risk.

**Minimum evidence-bearing controls:** Separate public explanation from secure intake; file quarantine; purpose-specific retention; accessibility; confirmed receipt.

**Negative / recovery probe:** Kill the intake provider mid-submit: a case number must not appear unless durable acceptance occurred..

**Maintenance and handover boundary:** Public organization holds substantive legal authority; developer implements specified technical controls.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
