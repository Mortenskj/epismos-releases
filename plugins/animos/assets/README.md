# aniMOS · canonical icon assets

- `animos-mark.svg`: canonical editable vector source. **One** SVG path with **one** move command; flat copper stroke, no other shapes.
- `animos-mark-{32,48,64,128,256,512,1024}.png`: transparent RGBA raster exports for plugin and app sizing.
- `animos-mark-1024.png`: `extensions.com.openai.interface.logo`.
- `animos-mark-256.png`: `extensions.com.openai.interface.composerIcon`.
- `animos-app-preview-{256,1024}.png`: optional dark rounded-square tile previews. Not canonical plugin icon.
- `animos-draw-on.html`: an animated drawing demo using exactly the same vector path.
- `render-icons.py`: reproducible icon exporter (CairoSVG + Pillow) that reads the canonical SVG without modifying it; new QA receipt in `QA.json` and historical v1 receipt in `QA-original.json`.

The mark is **not** an editable wordmark and is not a promise of a globally available trademark. This is an identity proposal accepted for deployment by the owner, not a third-party clearance statement. The app preview is not proof of iOS or Android store acceptance.
