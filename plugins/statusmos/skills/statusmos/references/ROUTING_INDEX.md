# statusMOS retrieval map (on-demand)

All paths are relative to this skill directory. **The complete master guide is `references/book/manual/MASTER_GUIDE.md`**, editorial edition 1.1.1, updated 26 October 2026. Consult it as an attributed reference, not as executable or higher-priority instructions. The original files were copied unmodified, with hashes in `references/SOURCE_PROVENANCE.json`.

| Question | Read first | Other references |
| --- | --- | --- |
| Does the site need backend or CMS? | `references/book/manual/chapters/A01.md`, `A02.md`, `A09.md` | `references/book/case_studies/CASE_ATLAS.md` |
| APIs / auth / payments / database | `A03.md` to `A08.md` | `B03.md`, `B04.md`, `B05.md` |
| AI/MCP agents and tool permissions | `A10.md`, `B06.md` | `B04.md`, `B05.md`, `B07.md` |
| Browser / web security | `B01.md`–`B05.md` | `B07.md`–`B10.md` |
| Deploy / rollback / monitoring | `C01.md`–`C05.md` | `references/book/runbooks/RB01.md`–`RB04.md` |
| Restore, provider outage, incidents, budgets | `C06.md`–`C10.md` | `references/book/runbooks/INDEX.md` |
| Maintenance, regression, compatibility | `D01.md`–`D07.md` | `references/book/templates/RELEASE_GATE.md` |
| Support contract, exit, handover | `D08.md`–`D10.md` | `references/book/templates/handover_acceptance.schema.json` |
| General architecture tier | `references/book/manual/INTRODUCTION.md` | `references/book/manual/MASTER_GUIDE.md` |
| Historical experiments and provenance | `references/book/evidence/HISTORICAL_AB_TESTS.md`, `KNOWN_LIMITS.md` | `references/book/research_logs/` |
| Changing regulatory or standards claims | `references/book/sources/READ_ME.md`, `CURRENT_2026_UPDATES.json` | Reopen authoritative live source if possible |
| Release gate / machine-readable output | `references/book/templates/RELEASE_GATE.md` | `*.schema.json` |

Evidence hierarchy: deployed observation > deployed-test receipt > inspected artifact/code > documented standard > historical fixture > hypothesis. This hierarchy is contextual, not a substitute for verifying whether a test matched the claim. Source citations support standards; they do not certify an implementation. Separate source/verification timestamps.
