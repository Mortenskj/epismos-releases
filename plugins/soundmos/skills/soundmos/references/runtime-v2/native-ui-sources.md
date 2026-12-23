# Dated UI source notes — S01/S03 rechecked 2026-10-24

S01: https://help.openai.com/en/articles/20001598-intelligent-ui-in-chatgpt
Sections: how it works, preferences, saved state, Work, Voice. Host-composed responses
may contain forms/buttons; exact layout varies. Some state can survive a thread refresh,
not a new thread. Product documentation is not a successful render in this session.

S02: https://developers.openai.com/plugins/concepts/skills
Instructions/resources can work without MCP. Skills guide workflows, not host capability.

S03: https://developers.openai.com/plugins/build/chatgpt-ui
Custom UI is an optional iframe resource associated with an MCP tool. Authoritative
business state belongs to the server/service; UI instance state is temporary. This
is not the same mechanism as S01. No new MCP deployment is included here.

S04: https://developers.openai.com/plugins/build/plugins
Preserve root identity, OpenAI extension and existing compatibility overlay.

S05: https://developers.openai.com/plugins/concepts/plugins
Start with the smallest sufficient architecture and keep headless tasks usable.

These are documentation receipts, not runtime acceptance. S02/S04/S05 retain the
earlier development reading; they were not all rechecked with S01/S03. Named host
tests must separately establish render/submission, account access, state lifetime
and actual loaded version; a successful account readback does not prove native loading.
Refresh only a decision-critical unstable claim. Do not keep model/plan ladders in core.
