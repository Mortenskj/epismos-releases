# aniMOS Studio · state and agent handoff

## Verified v0.1 capability

The HTML scene keeps local in-browser data. This does not mean ChatGPT has an open, writeable connection to it. `Kopiér scene-brief` places the current JSON plus revision instructions onto the clipboard, and `Gem JSON` exports the machine-readable scene. The reverse path is `Indlæs JSON`. A new ChatGPT turn or code agent can generate a new `.json` from that input.

State schema `animos.studio.v1`:

```json
{
  "schema": "animos.studio.v1",
  "product": "aniMOS",
  "revision": 1,
  "scene": "bounce-one-line",
  "parameters": {
    "speed": 1.0,
    "height": 1.0,
    "weight": 1.0,
    "depth": 0.35,
    "light": 1.0,
    "camera": "front",
    "grid": false
  },
  "timeline": {"progress": 1.0}
}
```

Strict allowed ranges are validated in `studio.mjs`; importing an unrecognized scene/schema fails without mutation. A handoff can be reversible by preserving the source `.json` and exporting the updated `.json` as a new file.

## How to make same-view GPT edits real

Do **not** describe a skills-only plugin as a live editing API. A persistent two-way Studio should have a separately hosted editor and a real connector or MCP App with narrowly scoped tools:

- `get_scene(scene_id)` → versioned state and capability schema.
- `patch_scene(scene_id, expected_revision, validated_patch)` → atomic update of allowed parameters, with conflict detection and undo receipt. Reject arbitrary executable JavaScript and unsupported paths.
- `snapshot_scene(scene_id, camera, viewport)` → rendered evidence with exact revision, backend and conditions.
- `list_presets()` / `restore_scene_revision()` → explicit state control, not silent drift.

That host must own scene state and rendering. ChatGPT may propose patch operations through granted tools; browser controls use the same state/revision. Tests must show that a GPT-initiated patch mutates the *existing* editor view and that another client sees the same revision. Rendering a revised attachment or another chat widget is **not** proof of same-view editing.

## Next bounded test

1. Serve this scene from a persistent local/hosted app with a revisioned JSON store.
2. Connect only `get_scene` and `patch_scene` with a strict parameter whitelist. Keep the approved SVG immutable.
3. Prove three actions: manual slider → GPT reads value → GPT writes a different permitted value → same tab visibly updates. Force a revision conflict to verify safe rejection.
4. Only then add geometry editing, multi-scene support or production persistence.

Until that integration runs, the local parser and ChatGPT brief export are **NOT real GPT control of a live scene**.
