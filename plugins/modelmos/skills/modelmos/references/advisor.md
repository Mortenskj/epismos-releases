# Optional Advisor adapter — sources checked 2026-10-10; Advisor API page rechecked 2026-10-11

Only read when ADVISOR is a justified strategy or explicitly under investigation. This is
not a plugin dependency, API connection, model switch or substitute for native tools.
Sources: [Advisor API](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool),
[trade-offs](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence),
[Claude Code](https://code.claude.com/docs/en/advisor).
These are provider documentation/measurements, not evidence about this user's tasks.

## Choose the actual mechanism

A native Anthropic Advisor is a server-side consultation during executor generation, not a
subagent that can independently edit files or use tools. A normal read-only subagent can
implement an advisory pattern on another host, but must be named as ordinary DELEGATE,
not claimed to be this API. Do not create an MCP server or new account just to mimic it.

The native advisor receives the full transcript, including system prompt, tools and results;
it has its own provider system prompt and no tools. It is not a customizable Full UBMA engine.
Confirm that the entire transcript is permitted for that provider/model and that context and
cost fit. Ordinary workers should still receive only the minimum sufficient task packet.
Do not infer an Advisor-specific effort from executor effort; the documented tool parameters
are model/call/output/cache controls, not a freely selectable per-advisor reasoning-effort field.

## Supported API path, not a fabricated runtime

For an already authorized application with actual Messages API access, the documented beta
header is `advisor-tool-2026-03-01`; the tool type is `advisor_20260301`, with name `advisor`
and an actually compatible `model`. Refresh compatibility for the installed API/model pair.
Do not hardcode a current frontier model as a universal default or use an incompatible pair.

The executor's advisor tool input is empty; writing instructions there does not transmit a
custom prompt. The server supplies context. Tools/commands are real only when exposed here.
In Claude Code `/advisor` can persist a user setting; do not silently run it to configure one
task. An already authorized session launch can use the documented session-only `--advisor`.
Launching that session is execution, not a read-only preflight. Check actual host/version,
allowlist and credit consent. A stored setting or accepted launch does not prove consultation.

## Operational limits — Advisor API page rechecked 2026-10-11

Pairing: the advisor must meet the documented minimum tier and be at least as capable as the
executor; an invalid pair returns 400 invalid_request_error. Resolve the pair against current docs.
Availability: Claude API and Claude Platform on AWS (beta); not Amazon Bedrock, Google Cloud
or Microsoft Foundry. On those hosts ADVISOR is not an eligible route; use DIRECT or DELEGATE.
`clear_tool_uses` context editing is not fully compatible with advisor blocks. The advisor's own thinking blocks
are dropped from its result before it returns to the executor.

Forcing: `tool_choice` `tool`/`any` is rejected by some current executors, and forcing cannot be
combined with manual `thinking: enabled`. Check the executor before relying on a forced call.
Advisor-side caching is the separate `caching` object (`ephemeral`, `5m` or `1h`), an on/off
switch kept constant for the conversation; documented break-even is about three advisor calls.
`clear_thinking` with `keep` other than `"all"` causes advisor cache misses (cost, not quality).
Count advisor caching in the token comparison; do not enable it for a single expected call.

Estimates: `count_tokens` returns executor first-iteration tokens only; estimate the advisor
separately with its own model. Documented typical advisor output is roughly 400–700 text tokens
(1,400–1,800 with thinking); the provider's hard-reasoning benchmark reported roughly
4,200–5,900 output tokens with `max_tokens` unset. These are provider
measurements, not this user's tasks; use them only as HEURISTIC sizing.

## Bounded consultations and failures

Set API `max_uses` explicitly from the remaining allowance; its default is unlimited and its
scope is ONE REQUEST. Repeated requests do not reset the product's task-level allowance.
Use advisor `max_tokens` separately (documented minimum 1024); executor max_tokens and task
budgets do not cap advisor inference. Do not invent a hard total-money/token guarantee from
these response caps. Verify application/host enforcement where a hard aggregate cap is required.

Consult for a concrete unresolved plan/decision or observed non-convergence, not automatically
before and after every minor task. Do not inject a blanket turn-two nudge or forced call;
provider examples are task/model-specific and can add overhead or harm performance.
Track unique server-tool call IDs and outstanding work. A max_uses error is not quality acceptance.
On errors, the executor may continue; required checks must still pass and usage is still counted.
Advisor error codes arrive inside the tool result (`max_uses_exceeded`, `too_many_requests`,
`overloaded`, `prompt_too_long`, `execution_time_exceeded`, `model_not_found`, `unavailable`);
advisor rate limits share that model's bucket. An executor rate limit fails the whole request (429).

For `pause_turn` with a pending advisor: preserve returned assistant content unchanged and use
the documented continuation with the same advisor tool and beta header. Do not fabricate a
tool result or blindly restart the task. Keep the pending call reserved. If the adapter cannot
both resume the pending call and enforce remaining task limits, stop automatic continuation
and report PARTIAL; do not remove a required pending tool or guess unsupported cap semantics.
If the executor also called a client tool in that turn, the stop reason is `tool_use`; the pending
advisor call runs at the start of the next request after the `tool_result` blocks are sent.
The advisor does not stream: expect a pause with keepalive pings and one whole result block.
Priority Tier applies to advisor calls only with a commitment on the advisor model.
Advisor results may be plaintext or encrypted. Round-trip their blocks verbatim; do not decrypt,
reconstruct or claim to have read opaque guidance. A truncated result is not a complete review.

## Accounting: do not hide the advisor

For final Messages response objects, top-level usage totals are EXECUTOR ONLY. `usage.iterations`
contains `message` (executor) and `advisor_message` entries. Choose exactly one counting path:
sum the iterations, OR add only advisor iterations to executor top-level fields. Never add the
whole iteration sum to top-level usage. Sum uncached input, cache creation, cache read and
output tokens once; thinking is already included in output. Price model/cache categories
separately with current rates only when monetary comparison is requested and supportable.

The optional [normalizer](../scripts/advisor_usage.py) implements strict final-response accounting
for explicitly supplied files. It rejects ambiguous/incomplete shapes and duplicate response IDs,
never opens links, calls models or executes advice. It always leaves whole_task_metered false:
manager, verifier, retries, failed/unreturned requests and synthesis outside those responses
still need reconciliation with the [whole-task receipt](receipt-format.md). A saved response or
synthetic fixture is not authenticated provider evidence. Preserve failed attempts.

No guarantee is made that Advisor reduces tokens or retains quality. Compare against adequate
DIRECT configurations, including the stronger model at lower effort when relevant. Cache-heavy
multi-model work may cost less money while using MORE tokens. Under the owner's token-saving
condition that is not sufficient justification for an automatic route.
