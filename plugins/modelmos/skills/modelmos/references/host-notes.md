# Host notes — Claude source refresh 2026-10-11; other sections 2026-10-09

Dated documentation guidance, not a live account/host observation. Read only the relevant
section. Recheck when the installed host/version, catalog or configuration differs. At build time, native
acceptance for this modelMOS candidate is NOT_RUN on every surface listed below. Distribution
support does not provide introspection, a scheduler, heterogeneous dispatch or billing control.

## ChatGPT ordinary Chat: web, mobile and desktop

Give Check/Profile/Handoff from accessible context. If no actual model-status tool exists,
CURRENT can remain unknown. A separately evidenced target is still recommendable. Use a
user-visible picker report only as that report, not backend telemetry. For an unresolved target,
request the relevant available options once or give provisional capability-level advice.
Do not apply Codex slash commands or local config paths to ChatGPT web/mobile. A short two-line
cue is text, not a model-switch widget. A request to advise never silently becomes execution.
Skills can be plugin-distributed across Chat/Work and Codex; concrete availability is conditional.
Sources: https://learn.chatgpt.com/docs/build-skills
https://learn.chatgpt.com/docs/developer-commands

## Codex: CLI, IDE, desktop; distinguish local from hosted execution

Use [surface preflight](surface-preflight.md). Official sources describe CLI `/status` and
`/model`, separate IDE/desktop controls, `codex debug models`, and app-server `model/list`.
These are different interfaces; never claim to have invoked a UI command through a shell.
`thread/read` can read a known stored thread without resuming, but only returned fields are
observations. `turn/start` executes; `turn/steer` does not supply turn-level model overrides.
A bundled catalog, including `codex debug models --bundled`, is not account entitlement.

Current docs: explicit spawn values override agent defaults, then parent inheritance applies.
If explicit spawn/agent defaults select a model with no corresponding effort, that model's
default effort is used. Custom agent-file model/effort fields can override resolved values.
Inspect the actual schema and effective overrides; do not write a global config to repair a
single run. Request both model and effort when a specific pair is intended. The host may expose
only part of the effective configuration; missing observation remains UNKNOWN.
Sources: https://learn.chatgpt.com/docs/developer-commands
https://learn.chatgpt.com/docs/app-server
https://learn.chatgpt.com/docs/agent-configuration/subagents
https://learn.chatgpt.com/docs/config-file/config-basic
https://developers.openai.com/siwc/token-sharing-open-source/codex-app-server

## ChatGPT Work / hosted tasks

Use the actual task environment and available native tools. Work is not proof of local Codex
filesystem/config access or freely selected per-child model/effort. Resolve tools, allowed
parameters and completion/cancellation semantics before Run; otherwise provide HANDOFF or
permitted direct work with the remaining gap. No unavailable-control installation fallback.
Sources: https://learn.chatgpt.com/docs/build-skills
https://learn.chatgpt.com/docs/agent-configuration/subagents

## Application-controlled OpenAI Agents SDK / Responses

A developer-controlled application can set each agent's model and ModelSettings. Global
RunConfig.model and non-null RunConfig.model_settings may override individual choices.
Read actual application configuration, then reported response/trace fields; an echoed request
is not full evidence of effective runtime or accepted result. Host integrations must supply
scoped read/dispatch interfaces and usage. This package neither installs that integration nor
creates credentials. Different hosted multi-agent products are not assumed to have identical
per-child control. No mid-turn steering or Evals platform dependency is required.
Sources: https://openai.github.io/openai-agents-python/models/
https://openai.github.io/openai-agents-python/ref/run_config/

## Claude Code (shared skill; verify the actual host)

Inspect its actual agent definition and exposed controls rather than OpenAI field names.
Official subagent docs support model and effort; environment overrides can take precedence,
including CLAUDE_CODE_EFFORT_LEVEL. Read only relevant non-secret settings. A role name alone
does not prove the selected model. Keep observed request/task metadata separate from defaults.
Source: https://code.claude.com/docs/en/sub-agents

The `.claude-plugin/plugin.json` overlay supplies the same name/version as the portable
manifest; `skills/modelmos/` remains shared. Load a directory or ZIP with session-only
`--plugin-dir` and invoke `/modelmos:modelmos`. Do not copy OpenAI manifest extensions into
the Claude overlay or install/change global settings to make one run work.
Source: https://code.claude.com/docs/en/plugins-reference

For a non-fork subagent, definition `effort` can be overridden per invocation on Claude Code
2.1.292+. `CLAUDE_CODE_EFFORT_LEVEL` takes precedence. Forced subagent-model configuration can
also override a requested model. Check relevant non-secret overrides and observed runtime;
the CLI version or an accepted request alone does not attest the effective effort.

For isolated tests, inspect `--restricted`, session settings, tool access and MCP controls
actually exposed by the installed CLI. Use a clean working directory and enforce permitted
file scope when supported. Plugin-agent permission fields can be ignored by the host;
an instruction forbidding reads is not a technical sandbox. Keep operator oracles/history
outside the runtime and inspect the real trace for scope violations.

## OpenCode (portable method; package/native acceptance NOT_RUN)

Identify V1/V2. V2 models use provider/model with an optional #variant. A subagent can have its
own configured model; changing a default agent does not replace a stored session selection.
The read V2 docs explicitly say agent request overlays are retained but not yet sent by the
session runner. Do not treat a parsed effort field as applied. Inspect provider/model variants
and actual session results. Do not auto-migrate configuration or add an OpenAI-only plugin field.
Source: https://opencode.ai/v2/docs/agents

## Optional native Advisor

For the Anthropic Messages API and Claude Code, consult the separately dated
[Advisor adapter](advisor.md). It is not an OpenAI spawn API. Native consultation,
ordinary advisory subagents and a same-model review are different mechanisms.

## Unknown host

Check/Profile/Handoff remain instruction-level methods if the host can read the skill. Do not
claim plugin-format support or execution without a documented exposed interface. Ask for the
single missing host/control only when it changes the outcome. No ranking can repair absent tools.

## Scope of support

One policy, different read/dispatch adapters. “Supported in documentation”, “local parser PASS”,
“plugin stored”, “skill loaded”, “native config observed” and “measured savings” remain separate.
No model ladder or universal effort vocabulary is frozen here; dated names, prices and defaults
are in [current models](current-models.md). Economic benefit needs the
[calibration protocol](calibration.md), not a newer model name or a success badge.
