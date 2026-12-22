# conductMOS Live Studio

Live Studio is an opt-in way to co-edit one conductMOS project on your own computer. Run the server with Python 3.10+ from the repository root. The last argument is a **separate** local file for the editable state and history.

~~~powershell
python plugins/conductmos/skills/conductmos/runtime/live_studio.py plugins/conductmos/skills/conductmos/runtime/Example.conductmos.json --state "$env:LOCALAPPDATA/conductMOS/rehearsal.state.json"
~~~

1. Open the private launch link shown in the terminal. Live Studio opens on the Canvas. The link grants Studio control, so keep it local. The browser removes the credential from the address after opening it.
2. Open **Live Studio** and select **Pair MCP client**. Give your local MCP client the temporary token as an HTTP bearer credential for `http://127.0.0.1:8765/mcp`. The Studio and MCP credentials have different permissions. A pairing is limited to one project and expires after one hour. **Revoke pairing** ends it immediately and discards any pending proposal.
3. Ask the MCP client to call `get_project_state` and then `propose_edits` using the returned project ID, revision and element IDs. Try `set_motion` with `backdrop=stream`, `text=cascade`, `wordGapMs=320` and `set_text` for one text element.
4. In the same tab, open **Preview proposal** to see the animated result. Select **Apply proposal** or **Reject proposal**. The client can also request undo for review. Your manual edits and applied proposals share **Undo**, **Redo** and **Revision history**. A manual edit that changes the base revision invalidates the pending proposal.
5. Use **Download project**, **Export presentation** or **Export notes** in the usual editor toolbar. The audience HTML includes the speaker material. Use the audience window for projection and share the file only with people allowed to read its embedded notes.

The loopback service is the authority while the tab is connected. A successful write stores a validated revision atomically, with an operation receipt for retry and at most 30 history steps. Large decks can reduce the undo depth. Keep one process per state file. To open a different project or start over, select a new state path on launch. The input JSON seeds a new state file and is never used to replace an existing session.

If the service stops, keep the tab open. Restart on the same port with the same state file and paste the new private launch link into **Connect**. The browser retries an interrupted write using its original operation ID. If another edit won the revision, **Download local draft** preserves your copy before you choose **Use server version**. An unsaved draft lives in the tab, so download it before closing or refreshing. Restarting the service clears the previous pairing.

The standalone editor still opens from a local file and accepts older conductMOS version 1 projects. The 0.4.0-rc.1 motion vocabulary is additive. The bundled example and manifests come from the existing source tree. Existing projects keep their motion settings or legacy static behavior, while new blanks have the motion defaults. If you change the player template, motion catalog or bundled example, run `python plugins/conductmos/scripts/sync_editor.py` to regenerate the editor.

## Tool scope

| Tool | What it does |
| --- | --- |
| `get_project_state` | Reads the paired deck ID, revision, selection, titles and motion settings. Specify a slide ID for its editable text and geometry. Notes are returned only on explicit request. |
| `get_history` | Reads recent revisions and authors for the paired deck. |
| `propose_edits` | Validates typed title, text, motion, notes, geometry and order edits, or additions of native text and shapes. The Studio user decides whether to commit. |
| `undo_last_edit` | Previews undo of the last committed edit for the Studio user to approve. |

Pairing grants read access to the tool fields for that project. If used from ChatGPT, returned fields enter the ChatGPT interaction. HTML graphic code and image bytes stay outside the tool response. Executable graphics can be edited in Studio and stay sandboxed in presentation playback. The offline player uses its original network-denying content policy and carries no Studio credentials.

## Private ChatGPT connection

OpenAI documents [Secure MCP Tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels) as an outbound route for private MCP. The Platform organization must associate the tunnel with the ChatGPT workspace. The runtime and connector operators need Tunnels Read and Use. Provisioning a new tunnel requires Read and Manage. OpenAI's [custom MCP server access](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) article lists full MCP support for Business and Enterprise/Edu and read/fetch access for Pro. On 2026-11-13, one signed-in Pro account successfully invoked the private conductMOS proposal tool from normal ChatGPT. Verify tool availability in the target account before relying on it.

After approval, use a separate private **conductMOS Live Studio** connection and a synthetic or approved test deck. Point an authorized tunnel-client profile's main channel at the loopback MCP endpoint. Pass the pairing credential only to that local upstream through the profile's `mcp.extra_headers` and, if needed for initialization, `mcp.discovery_extra_headers`, using a secure environment or file reference. The header value includes the `Bearer ` prefix. A current client supports disabling OAuth discovery for an upstream authenticated by static headers. Treat this as a candidate setup behind workspace access control, and verify the deployed profile and connector before sending any deck content. See the [client configuration reference](https://github.com/openai/tunnel-client/blob/master/docs/configuration.md#configuration-reference).

With the client running, confirm readiness, then add the private custom MCP server in ChatGPT web using **Connection → Tunnel**. For a quick check, ask ChatGPT to propose a title change. Observe the pending proposal and apply it in the already-open Studio. The committed revision should show the new title and AI as the source. Normal ChatGPT supplies model inference. The Tunnel runtime key is restricted to transport. The installed conductMOS authoring skill and the private companion have separate capabilities.

## Verification

~~~powershell
python -B -m unittest discover -s plugins/conductmos/tests
node --test plugins/conductmos/tests/editor-motion.cjs plugins/conductmos/tests/word-timing.cjs
node --test plugins/conductmos/tests/live-studio.browser.cjs
~~~

The browser test uses Playwright and an existing Chrome. Set `CONDUCTMOS_PLAYWRIGHT` to the Playwright module path if it is outside Node's normal module search. The test starts a loopback server with synthetic data and temporary credentials, then opens a fresh export in an offline Chromium context.
