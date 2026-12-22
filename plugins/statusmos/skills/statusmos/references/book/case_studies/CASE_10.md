## Case 10 — AI agent with MCP-connected tools

**Minimum architecture hypothesis:** R3 policy gateway + explicit approval, budgets, audit and version-pinned MCP.

**Critical user journey:** Read data; suggest action; obtain scoped consent; call tool; reconcile uncertain side effect.

**Main failure and abuse routes:** Prompt injection, excessive tool rights, cross-account actions, bill shock and replay.

**Minimum evidence-bearing controls:** Independent tool authorization; argument-bound approval; constrained egress; token/cost reservations; signed or digest-bound receipts.

**Negative / recovery probe:** Feed malicious retrieved text and legitimate requests to the same policy; unauthorized writes denied without losing normal reads..

**Maintenance and handover boundary:** Resource system owner grants privileges; agent builder enforces boundaries and checks MCP protocol compatibility.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
