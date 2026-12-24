---
name: animos
description: Use aniMOS to build, art-direct, animate, optimize or review interactive Three.js scenes, including product viewers, spatial explainers, shader studies and glTF pipelines, and to render time-driven Three.js scenes to MP4 video (explainers, motion graphics, intros, outros, social clips) with a storyboard, sound effects and voiceover timing. Use for Three.js or React Three Fiber implementation, material and lighting work, renderer selection, scene performance diagnosis, browser-based visual QA, and animated videos made from code, even when Three.js is not named. Not for editing existing video footage or for AI-generated photos or video.
---

# aniMOS · Three.js Studio

Deliver a working scene, a repeatable measurement, or a specific review finding according to the brief. Use project-local code and commands in either host. No MCP server is required. Resolve paths below from this file.

## Pick the entry point

- **Open Studio v0.1.** For a local, editable single-scene motion study use `../../studio/aniMOS-Studio-Live-v0.1.html` relative to this skill directory, or serve `../../studio/source/index.html` via `python -m http.server 4173` from `../../studio/source/`. Read `../../studio/README.md` and `../../studio/STATE-AND-AGENT-BRIDGE.md` before claiming integrations. Playback, shape, camera, lighting and JSON/PNG handoff are local; the text field is a deterministic parser, not a ChatGPT-connected live editor. Preserve the canonical bronze-line SVG, and do not treat scene variants as approved logo updates.

- **Start a scene.** Identify what the viewer must see or do, the target surface, and any supplied reference, model or locked brand choice. Make reversible defaults for missing details. For a product viewer in an empty project, run `python3 scripts/start-scene.py <new-project-path>` from this skill's directory. The copied README contains the local launch command. In an existing project, preserve its conventions and adapt the relevant pieces. The original lamp is an example of an execution standard, not a design to repeat.
- **Render a video.** For a linear piece the viewer watches rather than operates, such as an explainer, an intro or a social clip delivered as MP4, run `python3 scripts/start-scene.py <new-project-path> --example video` and follow [the video workflow](references/video.md). It covers a time-driven scene, a storyboard sheet, a draft and a final MP4, synthesized sound effects, and timing taken from a voiceover. Before the final render, open [the finishing round](references/finish.md).
- **Improve a scene.** Capture the current view, inspect the scene graph, active camera, lights, texture color spaces and render path. Choose a visible defect, e.g. a metallic part reads as matte because it has nothing bright to reflect. Preserve approved geometry, composition and interaction while correcting that defect. Compare on the same shot.
- **Diagnose performance.** Reproduce a representative action on the same device and build. Change one plausible bottleneck, record before/after and retain the image-quality comparison. Use [the performance field guide](references/performance.md).
- **Import a model.** Preserve the original. Validate, inspect, generate a separate candidate, configure its decoders, compare the rendered model, and test animation or selection when applicable. Start at [the asset workflow](references/assets.md).
- **Research a technique, course or tool.** Use [the resource atlas](references/resource-atlas.md). Prefer the installed Three.js revision's source and examples for exact APIs. The upstream AI index and current web docs can lead a project pinned to an earlier revision. Never treat a commercially available book as an accessible local file.

## Build the first frame

1. State the subject, primary action, one intended view and an acceptance test in ordinary project language. Work from the requested medium. For a product, the opening angle should reveal what is distinctive about its construction. For a spatial explainer, start with a readable relation or measurable change. For an abstract work, choose the movement rule and a clear resting frame. See [scene direction](references/direction.md).
2. Inspect the installed package and lockfile. Default to Three.js with WebGLRenderer for a conventional web scene, unless the repository or a concrete rendering requirement dictates another path. Keep React Three Fiber in an established React scene. Use WebGPU/TSL for a named capability and exercise the necessary fallback. Keep controls, loaders and effects on the same compatible revision.
3. Block a shot using untextured forms. Verify silhouette, screen occupancy, scale cue, cropping and room for any HTML controls at the requested sizes. Add plausible construction, critical edge detail, surface response, a motivated light or environment and grounded shadows. Tune each under the planned exposure. Add expensive effects only if their cheaper comparison fails the brief.
4. Implement interaction as a meaningful change of view, state or information. Give the essential action a named HTML control or equivalent accessible representation. Handle loading and inability to render, and avoid idle rendering for a static scene. Preserve ordinary scrolling on touch when the canvas shares the page.
5. Run the project through its normal entry point. Inspect the pixels and operate the interaction. Apply [the acceptance checks](references/acceptance.md) in proportion to the request. For a repair, recheck the original symptom and one previously working state. For a build, deliver the launch path, representative evidence, and any consequential untested condition. An unrun check stays unverified.

## Updating a working project

Consult the installed classes, official examples and migration notes before adopting new syntax. A screenshot from the old camera plus a saved model/texture manifest is a stronger baseline than a list of effects. Keep dependencies close to their use. Add a GUI, physics engine, browser MCP server or asset encoder only when a requirement or a recorded bottleneck pays for it.
