# aniMOS Studio v0.1 · acceptance receipt

Date: 2026-11-13. Local test container. Source: installed private aniMOS 0.1.1 for SVG and Three.js r187 modules.

## Mechanical and browser evidence (executed this turn)

| Criterion | Actual result | Evidence |
| --- | --- | --- |
| One continuous canonical logo path | PASS | SVG contains one `<path>`, one move, 11 cubic Bézier segments; `test_geometry.mjs` |
| Generates valid Three.js tubular geometry | PASS | 4810 vertices, 8640 tube triangles, path length 23.938 (model units); Node test |
| Native WebGL2 starts and renders | PASS under tested conditions | Chromium 144 via Xvfb and ANGLE/SwiftShader; `window.__aniMOS_STUDIO_EVIDENCE.webgl === true`; screenshot evidence |
| Modify height/depth/camera | PASS under tested conditions | Height 1.20, depth 0.75, camera 3/4; geometry redraws and screenshot differs from baseline |
| Playback, pause, timeline | PASS under tested conditions | `test_studio_webgl.py`: progress advances, pauses and scrubs |
| JSON import/export | PASS under tested conditions | Same schema round-trip, state restored |
| PNG export | PASS under tested conditions | Nonempty screenshot downloaded and stored |
| Local text instruction | PASS for supported phrases | Speed/weight changes, unsupported commands rejected visibly |
| Canvas2D projection fallback | PASS | Same Three.js geometry via 2D projector when WebGL blocked; `test_studio_live.py` |
| Desktop/mobile visual screenshots | INSPECTED | `evidence/` screenshot captures from Chromium |
| Persistent GPT ↔ same-tab changes | NOT_RUN / not implemented | Requires a separate revisioned app and an MCP tool/API |
| Representative physical GPU & Safari/Firefox | NOT_RUN | SwiftShader/Chromium alone cannot establish coverage |

WebGL evidence sample at rest: `three='187'`, `webgl=true`, `triangles=15424`, `drawCalls=3`. During playback, roughly `progress=.11`, `triangles=2792`, `drawCalls=4`. These are implementation counters for this one scene, **not benchmark results or hardware FPS targets**.

No custom backend was deployed, no plugin was republished, no source was pushed to GitHub, and no formal exact-N or goal-bounded loopMOS run was claimed. Several targeted QA revisions were performed, but they are not loopMOS ledger runs.
