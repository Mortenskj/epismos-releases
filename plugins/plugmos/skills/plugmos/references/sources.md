# Kildegrundlag og grænser

Kildebaselinen er læst 2026-09-13; skills-only plugin-packaging er læst igen 2026-09-22. Mutable host-/SDK-/protokolforhold skal genverificeres, når de er load-bearing i en konkret opgave. Kilder dokumenterer krav for deres scope/version; de beviser ikke installeret adfærd.

| ID | Kilde / læsebaseline | Brug |
|---|---|---|
| O1 | OpenAI plugin packaging, læst 2026-09-13 | root plugin/skills, valgfri MCP |
| O2 | OpenAI skills, læst 2026-09-13 | skill-frontmatter/afgrænsning |
| O3 | OpenAI plugin reference, læst 2026-09-13 | structured output, annotations, UI metadata |
| O4 | OpenAI host test/deploy, læst 2026-09-13 | reload/host-testgrænser |
| O5 | OpenAI ChatGPT Learn, "Build plugins", læst 2026-09-22 | portable skills-only plugin, `plugin.json` ved root, automatic skill discovery |
| A1 | agentskills.io specification, læst 2026-09-13 | name/description/folder |
| A2 | Agent Plugins schema 1.0.0, læst 2026-09-13 | manifestprofil |
| M1 | MCP 2025-11-25 transports | stdio, Streamable HTTP, SSE, sessions |
| M2 | MCP 2025-11-25 tools | schemas og execution errors |
| M3 | MCP 2025-11-25 authorization | HTTP-auth, token/scopes |

Denne pakke kopierer ingen tredjeparts-skills/scripts. Den tilføjede [skills-only distribution-reference](skills-only-plugin-distribution.md) bevarer den 2026-09-22 observerede distribution-vs-routing-grænse.
