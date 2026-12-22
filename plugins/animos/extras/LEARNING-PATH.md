# Learn on one object

**Recommended first project:** keep the Kyst lamp for the first three exercises. The folds, bent arm and brass fitting make it possible to tell whether a change improved the render. Then build a different object from an empty project to learn which decisions transfer.

| Session | Make one change | What to observe | Reading or tool |
| --- | --- | --- | --- |
| 1 · Camera | Change the Front angle enough to reveal how the shade hangs while retaining the complete foot. Keep a narrow portrait shot. | Do the hanging joint and silhouette still read at thumbnail size? Does the same view contain too much empty space on a phone? | Official camera examples and responsive rendering. Open the local scene and rotate before changing code. |
| 2 · Light | Relight with one broad key from the opposite side. Lock camera, geometry and finish. Compare the same shot. | Which faces of the folded paper brighten? Did the cast shadow move correspondingly? Is the wood still distinct from the paper? | The lighting chapters of Jeremy Birn's *Digital Lighting and Rendering*, or the public chapters of *Discover three.js*. |
| 3 · Surface | Model one physical change, e.g. a tighter highlight on a lacquered strip or a more visible edge radius. Freeze exposure. | Does the cue persist in the side view? On close inspection, do the material and construction agree? | Color management and standard/physical material docs for the version in the project. |
| 4 · Your asset | Export a small authored GLB. Inspect it, compress a copy and load both in Three.js. | Compare named parts, extent, silhouette and any detail used in an interaction. Time first use with the decoder included. | Blender, glTF Transform, Khronos Validator and GLTFLoader. Reuse the pinned asset tools. |
| 5 · Deliver | Build a fresh scene around your own brief. Add one meaningful action, final fallback and actual browser checks. Test it on the weakest device you intend to support. | Keep the baseline and candidate shots. Record one number that matters for this scene and one visual decision the metric could not make. | Plugin acceptance guide, Playwright or a browser bridge, DevTools Performance. |

## Brief for an agent

A brief can fit in one paragraph: subject and distinguishing physical detail, purpose of the scene, the user's primary action, the minimum supported device/browser, and the design decisions already approved. A single reference with an explanation of what to preserve usually beats a list of style adjectives. If the goal is to explore, propose two candidate shots within one scene first; locking the wrong viewpoint can waste more time than changing a shader.

## When to add tools

Use Blender when procedural meshes stop being a practical way to express the actual object. Add browser automation as soon as a human reviewer needs to compare repeated states or verify a fallback. Introduce a texture transcoder only when texture residency or transfer is a demonstrated constraint. Adopt WebGPU/TSL for a feature that benefits from it and verify the fallback on the target browser. The resource atlas links the tool, the reason to use it and the corresponding evidence.
