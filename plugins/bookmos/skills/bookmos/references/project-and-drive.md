# Project source, references and resumption

Use a compact working record in conversation for simple tasks. Create a structured source when delivering, saving or resuming a substantial work. This package's [book template](../assets/book-template.json) is an editable record shape, not an executable database or a requirement to fill every field before writing.

## Source ownership

Keep stable book, unit, character and asset IDs. Sequence position is separate: moving page 3 does not create a different character or image identity.

Record:
- Brief: language, medium, audience, reading situation, experience, output and constraints.
- Story: premise, disposition, narrative characters and exact copy per unit.
- Assets: actual locator, revision, role, provenance, acceptance state and permitted variation.
- Units: revision, current event, exact copy, image contribution/intentional contrast, continuity, composition, references and output assets.
- Checks/findings: inspected revision, evidence locator, result, owning stage and resolution.
- Decisions/approvals: who selected what, scope, exact revision and user/delegated origin.
- Exports: actual locator, source revision, included assets, checks and limitations.

Keep planned references separate from available assets. Never use invented file IDs, hashes, screenshots or approvals. Preserve unknown fields when editing older source formats. For an older book.json, retain stable IDs and existing facts, add only needed records, and do not overwrite the original before a verified save.

## Change and invalidation

Compare the expected source revision before writing. Increment revisions on actual changes. Mark only dependent checks stale:
- Copy change: language and affected layout/export.
- Unit order/action change: sequence/continuity and affected art/layout/export.
- Identity/style master change: dependent visual checks and affected art.
- Asset replacement: its unit proof and exports using it.
- Layout/profile change: composition/text fit and relevant output.

Never carry an approval onto a different revision. An accepted master remains accepted for its own revision even when a new candidate exists. Preserve history without treating rejected candidates as current authority.

## Project storage

The installed plugin requires the Google Drive connector. Use Drive only when the user asks to save or resume work. For other tasks, keep the working record in the conversation. Use only storage actually available in the host and authorized by the user; follow the host's own persistence instructions. Do not contact another MOS plugin.

For Drive when requested:
1. Identify the intended project/book and folder scope from the request or existing authorization. Ask only if truly unresolved.
2. Read current source/revision and required assets before continuing or overwriting.
3. Write the new source and necessary assets to the authorized destination.
4. Verify returned file IDs and readback/content. Label saved only after success.
5. On conflict or unknown upload outcome, read current state before retrying. Do not blindly overwrite or duplicate.
6. Link exports to their exact book revision and asset set.

An ambiguous “continue my book” needs identification of the real source; do not reconstruct it from memory as though it were retrieved. If source or controlling references are missing, continue only independent work and name the missing dependency. Do not restart intake when a valid source already answers it.

A chat panel or local download is not guaranteed cross-chat storage. A PDF alone is not the editable book source.
