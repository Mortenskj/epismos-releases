# Four historical local A/B mechanism probes

**Scope warning:** These are results reported by an earlier deterministic synthetic test suite (24 October 2026), not freshly executed in this English revision. They do not compare AI models or prove real production security.

| ID | Naive/baseline fixture | Controlled/alternative fixture | Narrow result and exclusion |
|---|---|---|---|
| A06 | 32 replayed events produced 32 internal effects | Same 32 events produced 1 internal effect | Internal SQLite-style idempotency in this test; not externally guaranteed exactly-once processing. |
| B06 | Nine proposed actions accepted, seven unauthorized | All seven unauthorized rejected; two legitimate allowed | Enforcement gateway behavior under synthetic inputs; not an LLM prompt-injection success-rate benchmark. |
| C06 | Six backup files accepted by presence-only check | Only one complete backup accepted by restore validation | Restore data validation improved outcome on these six samples; not a measured production RTO/RPO. |
| D06 | Original cache logic passed 3/8, narrow patch 4/8 | Contract-preserving patch passed 8/8 | Tests require authorization, existence and version checks; not a blinded engineering benchmark. |

**Method discipline:** Both arms should have matched inputs, frozen evaluation criteria and recorded outputs. This English edition has neither rerun nor tampered with the historical fixtures; it retains the narrow result and limitation. The original experiments may be reproduced separately using synthetic data in an authorized environment.
