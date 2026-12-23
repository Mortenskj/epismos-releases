---
name: soundmos-vault
description: Save or resume explicitly approved soundMOS songs, parallel language masters, style history, independent favorite style snapshots and album state in the resolved Google Drive Studio Vault. Use for gem, current version, gem style, gem til favoritter, album, fortsæt song, or explicit Vault fallback. Explicit TEST_ONLY requests use only the isolated test root the user names; ordinary music work never requires Drive.
---

# soundMOS Vault

Valgfri Studio Vault-persistence til soundMOS.

Read and follow the entire [Vault scope adapter](references/vault-adapter.md), then the existing [Studio Vault method](references/studio-vault.md). For explicit TEST_ONLY operations, the named test root wins over generic root discovery. Normal operations resolve a verified normal root; never infer promotion or switch storage modes from the plugin name. Execute the smallest authorized save or read-only resume. Never substitute ChatGPT-memory for Drive.

Use the exact pending lyrics/style/locks from the calling conversation. A clear “gem den” selects that pending version; if a material version choice remains ambiguous, ask only that choice. Mark own unaccepted edits PROPOSED. Preserve language masters and fields outside the write scope.

On missing tools or permission, report VAULT_NOT_CONNECTED or PARTIAL_SAVE, retain pending state and return an explicit fallback instruction; never simulate a save or readback. A tool's successful write response alone is insufficient. Verify actual document text, current style snapshot, changed history/index rows and parent chain. Return the concise receipt required by the adapter.

If the host omits this skill in a later turn, the user must reselect **soundMOS** using the native plugin selector / @ picker before sending the explicit Vault request. A plain-text skill name or a previous turn's load does not establish current availability. Keep pending content; do not invent current readback or force the user to reconstruct available state.
