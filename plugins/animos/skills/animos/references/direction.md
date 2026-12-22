# Art direction for real-time scenes

## Start with the question the image must answer

| Brief | First frame | One worthwhile interaction | Observable failure |
| --- | --- | --- | --- |
| Product or material viewer | Three-quarter or profile shot that reveals how the parts join. Set a real-world scale cue. | Select two finishes under the same light or inspect the defining joint. | Viewer cannot see the change at the default size, or a highlight obscures the detail. |
| Spatial explainer | Separate the elements whose relationship matters. Keep labels in HTML where practical. | Move one control through two named states and show the consequence. | The viewer has to orbit blindly to understand the comparison. |
| Environment or architecture | Choose an eye height, approach, foreground and a distant anchor. Protect verticals if the brief needs them. | Compare two lighting conditions or reach a meaningful second viewpoint. | Scale is ambiguous or navigation strands the camera inside geometry. |
| Generative art or shader study | Define a strong silhouette or stable compositional field. Seed the randomness. Save a representative moment. | Let one control expose the underlying rule. Offer pause or a still representation. | Movement is the only source of interest, or multiple controls make the work unreadable. |
| Realtime interaction or game | Establish the playable camera, purpose, input and response first. | Implement one complete action and feedback cycle. | Graphical detail hides cues or a single expensive frame disrupts input. |

## Product lighting recipe

1. Choose a defining feature and a reference description, e.g. smoked oak wrapping a pale shade, with a visible seam where the two materials meet. Use supplied photography as a viewpoint and surface reference. Confirm rights separately before shipping photography as an asset.
2. Block the hero object, floor and camera in a neutral clay material. Test the first frame at thumbnail size. If two overlapping forms read as one, change the camera or proportions before texturing.
3. Decide which surfaces should reflect a source. Place a broad bright area or environment lobe where the curvature will pick it up and leave a darker region on the opposite side. Compare the specular response on a close shot. Metallic surfaces need something to reflect. Control the highlight width via roughness and light shape.
4. Make the construction credible: a small bevel at a manufactured edge, plausible wall thickness, a cap at a join, consistent grain direction and believable contact with the support. Keep microdetail within the pixel scale in the final view. A geometry bevel changes the silhouette; a normal map can only modify shading.
5. Apply material response independently from color. Keep metals, coated dielectrics and diffuse wood distinct. Tag color textures as sRGB where appropriate, keep roughness, normals and metallic data in their data space. Leave well-formed glTF loader assignments alone unless a measured defect justifies overriding them.
6. Render once at the intended exposure with post effects disabled. Increase background separation, reshape the highlight or adjust the key before adding bloom, depth of field or edge darkening. Keep text and essential controls out of the post chain by drawing them in the DOM.
7. Check composition at both aspect ratios. Calculate camera distance or orthographic bounds for the limiting dimension, reserve overlay space, and set orbit limits to useful angles. Fix one default frame, one detail frame and optional user control.
8. Save the exact framing and compare the next pass under the same camera, time, light and viewport. On revision name the cue that improved. A screenshot answers how it reads in that shot. A short camera sweep reveals temporal aliasing, reflections that collapse at the side, and transparent-surface sorting.

## Renderer and material decisions

- **Core WebGL2.** A product viewer with PBR materials, a few light sources and camera presets has a direct path with WebGLRenderer. Pair core and addons from the same revision. Use a documented output transform once. Where the WebGL effect composer is used, the usual output pass handles tone mapping and conversion to the display color space.
- **WebGPU or TSL.** Choose it for a capability such as GPU compute or node-based shading. Initialize as the pinned revision documents. Use its node-based post pipeline. Test WebGPU and its WebGL2 fallback when both are promised. A fallback backend cannot deliver an arbitrary WebGPU-only operation without an alternative implementation.
- **R3F.** Use it when the scene participates in a React application or React owns the interaction state. Keep rapid transforms in the render loop or event handlers as appropriate. Reuse objects outside that loop and avoid per-frame React state updates. Demand-mode scenes need an invalidation on imperative changes. Check which instances the renderer disposes and which are externally cached.
- **Real-time vs baked.** For a static product plinth, a baked occlusion texture, soft contact plane or precomputed environment may give the right visual cue at lower cost. For a moving key or moving object, verify that baked lighting and shadows remain physically coherent.

[Three.js color management](https://threejs.org/manual/pages/color-management.html) · [WebGPU migration](https://threejs.org/manual/pages/webgpurenderer) · [WebGL effects](https://threejs.org/manual/pages/post-processing.html) · [WebGPU effects](https://threejs.org/manual/pages/webgpu-postprocessing.html) · [R3F performance pitfalls](https://r3f.docs.pmnd.rs/advanced/pitfalls)
