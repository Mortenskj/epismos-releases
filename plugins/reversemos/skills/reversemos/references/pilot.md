# Editable component example

Use [the local editor](../assets/pilot/index.html) as a small source-adaptation
example when the task fits an editable card. It reuses vendored SVG.js 3.2.6
for shapes, text, attributes and SVG serialization. Its MIT notice is in
[the dependency licence](../assets/pilot/vendor/LICENSE.svgjs.txt).

Copy the complete assets/pilot directory. Open index.html in a browser or serve
the directory with an existing local HTTP server. There are no runtime network
requests, package installs or account requirements. Edit the title, fill, radius
and horizontal position; export SVG or save/reopen the JSON configuration.
Keep all files and the licence when sharing the folder. Read app.js for changes;
do not load vendor/svg.min.js into model context unless diagnosing that dependency.

The editable card is a functional candidate, not approved MOS logo artwork.
It uses simple semantic UI, no invented copper-thread asset or recovered Figma
internals. It does not import arbitrary SVG or support a whole design editor.

Acceptance for adaptations: changes appear on the card; exported SVG contains
them and renders; saved configuration reopens and remains editable; invalid
configuration preserves the current document and reports failure.
