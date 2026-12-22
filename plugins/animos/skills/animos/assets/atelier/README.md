# Kyst · Atelier Forms

An original, editable product study. A rounded bent-oak section supports a pleated paper shade. Three.js draws every visible part of the object. The photographic-style fallback is a still captured from the same scene.

## Open and change it

From this directory, run `npm start` (or `node server.mjs`, Node 18+) and open **http://127.0.0.1:4173**. No install or network connection is required. To make a single file you can double-click or send as an attachment, run `npm run standalone` and open `kyst-standalone.html`. Optionally pass a destination with `node standalone.mjs /path/to/output.html`. The standard source-directory entry point needs the local server for ES modules.

- In `scene.js`, edit `makeArm()` for the bent profile and `makeShade()` for the radius/height profile and fold count. The three poses and the wood palette are at the top. The Detail view deliberately crops the foot to show the shoulder and folds.
- In `style.css`, change the stage gradient and editorial layout. Keep typography and actions in HTML so they remain selectable and keyboard accessible.
- Choose Front, Side or Detail, or drag on the object. Focus the canvas and use the arrow keys to rotate by 15°. Home restores the front view. Finish changes and camera presets take effect immediately. The page carries no automatic rotation, easing or scroll-driven motion.
- A missing WebGL2 context or disabled JavaScript leaves the current front-view poster and material description available. Refresh the poster after geometry, camera or lighting changes.

## Refresh the fallback after an edit

Keep the source preview running. In a second terminal in this example's directory, with Playwright for Node and its Chromium browser available, run the included [capture helper](refresh_poster.cjs).

```sh
node refresh_poster.cjs http://127.0.0.1:4173 poster.webp
```

It captures Front/Natural into a transparent WebP with the actual shading and cast shadow. It removes only the surrounding page background. A 12-pixel clear perimeter must have alpha at most 2/255. The helper widens the shot for a long horizontal shadow, while keeping vertical framing fixed. It rejects a clipped upper/lower edge, an empty frame or a failed WebGL scene and preserves the old file. For a vertical failure, inspect the Front camera target/span and the key-light direction in the **live** view before trying again. The fallback scales the captured plate to the height of the supplied stage; shadows may legitimately leave the viewport on smaller devices. When the capture succeeds, rebuild the standalone file and run the marketplace’s `verification/check_scene.cjs` on it.

## Why the scene is inexpensive

The paper corrugations are mesh geometry and the grain is a generated, deterministic sRGB texture. There is no model, HDRI, web font or other network download. A single cached shadow map and a contact patch anchor the lamp to the studio floor. The camera moves around a static object. A single queued frame handles changes and resize events. The drawing buffer is capped at 1.5× display density and 2.2 million pixels. Resource disposal runs on a non-persisted page exit. In an SPA, call the disposer returned by `mount()` on unmount.

The editable runtime includes the unmodified Three.js r187 ES modules, published as `three@0.187.0`, and its MIT license at `vendor/LICENSE-three.txt`. The portable export embeds that license. To update, replace **both** modules from the same upstream release, verify their hashes against that release, and repeat the browser checks. This starter intentionally avoids a second framework.

### Sources

[Three.js r187](https://github.com/mrdoob/three.js/tree/r187/build) · [Color management](https://threejs.org/manual/pages/color-management.html) · [Rendering on demand](https://threejs.org/manual/pages/rendering-on-demand.html) · [Resource disposal](https://threejs.org/manual/pages/how-to-dispose-of-objects.html) · [LightShadow](https://threejs.org/docs/pages/LightShadow.html)
