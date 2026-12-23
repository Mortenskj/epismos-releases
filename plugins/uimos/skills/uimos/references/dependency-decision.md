# Dependency decision record

Use when adding or replacing a UI tool, library, asset family or design-to-code path. For a simple change already covered by the incumbent system, do the change without opening a procurement exercise. The catalog is a dated discovery aid, not a safe-version database or a census.

Record:

- Missing capability and the user task it supports.
- Existing stack and native/incumbent options inspected.
- Candidate artifact: exact package, release/commit, source URL and retrieval date.
- Behavior, styling and source ownership boundaries.
- License observations for code, icons, fonts, templates and docs separately; required notices.
- Maintenance state and migration/upgrade responsibility.
- Smallest representative integration and a material failure condition.
- Executed checks and remaining unknowns.
- Decision: keep, adopt, adapt, defer or reject, with reason.

Do not call a public repository open source solely because its files can be read. Do not call a dependency secure or accessible solely because of reputation. Inspect the artifact being shipped and check the integration. Do not install all catalog candidates. Use exact sources for the shortlisted capability, then stop when evidence distinguishes the decision sufficiently.

The research catalog has 33 entries and intentionally includes a source-available counterexample. Its licensing observations describe the retrieved surface; they are not a general legal determination or supply-chain audit. Runtime software versions must be revalidated when adopted. [OSS-028]
