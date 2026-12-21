# Kildegrundlag og grænser

Denne rc3-kandidat genbruger rc2's dokumenterede kildebaseline uden ny bred research. Mutable host-/SDK-/protokolforhold skal genverificeres, når de er load-bearing i en konkret opgave. Kilder dokumenterer krav for deres scope/version; de beviser ikke installeret adfærd.

| ID | Kilde / rc2-læsebaseline | Brug |
|---|---|---|
| O1 | OpenAI plugin packaging, læst 2026-09-13 | root plugin/skills, valgfri MCP |
| O2 | OpenAI skills, læst 2026-09-13 | skill-frontmatter/afgrænsning |
| O3 | OpenAI plugin reference, læst 2026-09-13 | structured output, annotations, UI metadata |
| O4 | OpenAI host test/deploy, læst 2026-09-13 | reload/host-testgrænser |
| A1 | agentskills.io specification, læst 2026-09-13 | name/description/folder |
| A2 | Agent Plugins schema 1.0.0, læst 2026-09-13 | manifestprofil |
| M1 | MCP 2025-11-25 transports | stdio, Streamable HTTP, SSE, sessions |
| M2 | MCP 2025-11-25 tools | schemas og execution errors |
| M3 | MCP 2025-11-25 authorization | HTTP-auth, token/scopes |

Originalt kildearkiv: `ai-knowledge-pack-2026-09-13.zip`, SHA-256 `7471fbe15eda37c5be1f1815c430ba17a31da35a9f3bba87f99f5be153256d8e`. Det er provenance, ikke upstream-autenticitet eller runtimeaccept.

rc3 kopierer ingen tredjeparts-skills/scripts. Det tidligere `mos-integration.md` er fjernet fra runtime: R4b's SIMPLIFY-signal og R3-parity gav ikke beslutningsbærende evidens for at gøre særskilt MOS-kompatibilitetsprosa til en permanent plugMOS-runtimeafhængighed. Canonical projekt-/TASK-/DECISIONS-autoritet ligger uden for releasepakken.
