# Surface preflight — read only, bounded

Read for Diagnose, an unfamiliar host, unresolved target controls or Run admission.
A routine Check with an applicable known target does not need a new inventory.
This method adds no tools. Diagnose never starts models, edits settings or installs software.

## Three independent questions

1. CURRENT: what model/effort is actually reported for this session/turn, and by which
   trusted host observation? UI/user reports, configured defaults and observed runtime
   are distinct. UNKNOWN is a valid observation. A model identifying itself is not telemetry.
2. TARGET: what eligible configuration should the task use? A separate known option can
   be recommended even when CURRENT is unknown. A provider catalog documents compatibility,
   not necessarily account access. State provisional availability when only generic docs exist.
3. EXECUTION: can the host perform the authorized dispatch with the required controls,
   permissions and bounds? A recommendation never grants permission or proves a switch.

Inspect only the first useful source: existing session/tool metadata, applicable in-context
profile, then a narrowly scoped native read or operator confirmation. Stop after one bounded
read path and at most one technical retry; do not crawl all config/history files for a small
recommendation. Freshness is tied to host/account/config and task, not an arbitrary cache TTL.

## Decision under partial visibility

- Known eligible target, unknown CURRENT: give the target and its task-specific reason;
  disclose unknown current only where a keep/switch claim depends on it.
- Known CURRENT, no alternative evidence: distinguish “direct completion is reasonable”
  from “this model/effort is cheapest”. The latter is not established.
- Only a generic catalog: identify a provisional compatible target, not verified entitlement.
- No exact target: TARGET UNRESOLVED; give a useful capability recommendation and one precise
  missing read/UI observation. Do not invent a model ID or an effort mapping.
- A deterministic tool meets acceptance: DIRECT TOOL; model selection is not necessary.
- Missing required execution controls: HANDOFF or partial direct work where authorized;
  do not fake a spawn, silently fall back to an expensive model, or turn Check into Run.

## Read boundaries

A user-facing slash command is not automatically a callable agent tool or shell command.
Never run `/status` in a shell, start `codex exec` to inspect the parent, resume a thread,
create a billable request, lower permissions, or read credentials as a detection shortcut.
One configuration file is a configured default, not proof of active runtime after overrides.
A local process is not proof that a cloud thread uses the same configuration.
Do not parse whole histories or expose raw prompts, secrets or unrelated environment variables.
When a user must act, request only the relevant fields, not a complete diagnostic dump.

For a known session, a documented read-only status/thread endpoint can be used only if actually
exposed and scoped. Bind evidence to that session and relevant turn; account metadata, catalog
entries and stale startup events are not current-turn observations. An app-server protocol
method is not a tool unless the current host actually exposes access to that server.

See [host notes](host-notes.md) for dated, surface-specific paths. Separate distribution,
selection, loaded bytes, method use, dispatch and result quality. A logo, `$` or `@` token,
UI badge, backend version or answer style alone proves none of the remaining layers.

## Codex: use an existing read path, not a new execution

First identify client (CLI / IDE / desktop) separately from execution location
(local / hosted). Use actual exposed schemas; these are alternatives, not a mandatory chain.

- Native metadata/status tool: read the current identified session and relevant turn fields.
  Record source/time. If it supplies only configured defaults, do not call them observed effort.
- Existing app-server connection: `model/list` provides catalog options; `thread/read` can
  inspect an identified stored thread without resuming. Read only fields actually returned;
  neither endpoint universally supplies current effective effort. Do not start a server or
  infer a session ID just to inspect another conversation.
- Local CLI with an authorized shell and no suitable metadata tool: check the installed
  version/help, then `codex debug models` if supported for a catalog, not the running model.
  `--bundled` is explicitly an offline/bundled catalog; normal refresh may use the network.
  Neither is a billing/entitlement oracle. Its raw schema may differ from `model/list`.
- CLI user UI: ask for only model/effort from `/status` or `/model`; `/debug-config` helps
  diagnose precedence. These are user commands, not shell instructions for the assistant.
- IDE/desktop user UI: request the displayed model and reasoning control relevant to that
  client when runtime identification matters. Do not assume the CLI `/status` fields exist.
- Hosted Codex/Work: use the hosted task's metadata and controls. Local user configuration
  is not evidence for the hosted worker. If no read interface exists, preserve UNKNOWN.

Choose the shortest relevant path and stop when the decision is adequately supported. Do not
require an operator screenshot when a known target already permits a useful recommendation.
Do not turn a generic command inventory into a detection claim. Before a mixed-model run, read
actual spawn schema and custom-agent/default overrides; request model AND effort when selecting
an exact pair, then report observed fields independently. No background probing or auto-install.

### Optional saved-catalog check

With a saved actual Codex `model/list` JSON-RPC result and file/Python access:

```sh
python scripts/catalog_gate.py supplied-model-list.json --model EXACT_MODEL_ID --effort EXACT_EFFORT
```

Paths above are relative to this Skill directory. The script reads only the explicit local file;
it never fetches a catalog or calls a model. Use no script for an obvious two-line Check.
A terminal page can follow earlier pages. If the model is absent and the saved page ends
with `nextCursor: null`, the gate returns `PAGE_COVERAGE_UNVERIFIED` unless the caller supplies
`--first-page`. Supply that flag only when the producing request omitted the cursor or set it
to null. A first page with an explicit null next cursor covers that request's provider and
visibility filters. A matching entry can establish compatibility on any page.
Its default is the catalog's default, not the economically optimal effort. Hidden choices require
explicit review. `SUPPORTED_IN_CATALOG` proves only the supplied entry's compatibility. Keep the
catalog's host/version/provider/date and provenance outside the helper result; reject stale or
cross-host mapping before dispatch. Actual permissions, tools and modalities need separate checks.

Save the supplied model/list result as UTF-8 (with or without BOM). The gate accepts that
encoding, emits ASCII-safe JSON, and uses exit 0 for supported catalog membership, 1 for an
unresolved/unsupported selection, and 2 for invalid input. These exit codes are not task
acceptance, actual entitlement or an applied configuration. Raw `codex debug models` output
must not be relabeled as model/list without checking its actual schema.
