# Acceptance in the browser

## What to accept

Define the user's visible task before testing. For a viewer, record whether the distinguishing feature can be seen and inspected. For a configurator, confirm the selected option changes the correct physical surfaces and preserves the camera. For an explainer, confirm the control reveals the relation the viewer needs to understand. A successful build, populated DOM or nonempty canvas cannot establish any of those by itself.

**Matte ceramic check.** Use the same framed shot at two controlled light angles. Look for a broad highlight that moves across the curved surface, a readable rim, and a contact shadow at the foot. If the rim disappears against the background, change the key or background before changing the glaze. This is a visual test for this brief, not a universal ceramic material recipe.

## Capture and operate

| Check | Evidence to collect | Failure that changes the work |
| --- | --- | --- |
| Default frame | Inspect a screenshot at the intended desktop width and a narrow portrait size. Thumbnail the shot. | Subject disappears behind controls, upload progress vanishes into a blank canvas, product silhouette is unintelligible. |
| Actual 3D | Move the camera or change a material. Compare canvas pixels and the selected control. Record actual graphics backend when available. | UI labels change while the view stays frozen, or the browser silently displays the poster throughout. |
| Keyboard and focus | Enter from earlier page content using Tab, operate the named controls, leave the viewer. Check visible focus and the announced selected state. | Pointer is required, focus is trapped, or controls have no accessible names. A DOM snapshot alone cannot establish visual focus. |
| Motion and touch | Repeat with reduced motion on. For scrollable pages try a vertical gesture starting over the canvas. Test the alternative to dragging. | Camera travels despite a requested motion reduction, controls disappear, or the viewer holds page scroll hostage. |
| Entry and failure | Test fresh load, missing model/decoder when relevant, and blocked WebGL. Preserve the meaningful poster, explanation or equivalent view. | A blank rectangle is the only response, or controls continue claiming success after graphics fail. |
| Performance | Record device, browser, renderer/backend, DPR, viewport, build, cold/warm state, action and samples. Retain the comparison shot. | Target missed on representative hardware, expensive rendering continues after settling, or memory grows over repeated mount/unmount cycles. |
| Delivery | Reopen the built output from the documented route. Test a fresh checkout or corrected relative base path where relevant. | Only the author's development path, cache or credentials make it work. |

For deterministic screenshots fix the camera, seed, time, viewport and DPR, wait for actual scene readiness, wait for webfonts when used, and keep the browser, OS and graphics stack comparable. Inspect any changed region before blessing a baseline. Automate pixel differences for regression only after a human or a visual reviewer has inspected the first baseline. A software renderer is useful for correctness and regressions. Device timings and energy use need target hardware.

## Reusable acceptance prompts

- **Build:** “Use the installed Three.js Studio skill. Create a product viewer for [object] in this repo. Its defining feature is [detail]. Start from [reference or description]. The user must [action]. Deliver a run command, narrow and wide views, and the result of the keyboard and graphics-fallback checks.”
- **Improve:** “The object looks like molded plastic. Preserve the approved shape, framing and UI. Diagnose the material under a neutral environment, change one physical cue, compare the same detail shot, and explain the change you kept.”
- **Optimize:** “Dragging stutters on [device]. Capture a baseline during the same orbit. Check draw submissions, fill rate, and texture/first-use costs. Keep the smallest change that preserves the approved shot. Give me the before/after numbers and their collection conditions.”
- **Read-only review:** “Use the installed Three.js Studio skill. Inspect the current viewer. Return the three most consequential observed defects, each with reproduction, location and minimum repair. Mark checks you could not operate.”

[Playwright snapshot testing](https://playwright.dev/docs/test-snapshots) · [Three.js responsive design](https://threejs.org/manual/pages/responsive.html)
