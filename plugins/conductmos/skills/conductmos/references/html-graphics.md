# Sandboxed HTML graphics

Read the runtime schema before creating an HTML element. The current format uses normal canvas fields plus `type: "html"`, an accessible `title`, and `code` containing the graphic's HTML document or fragment. The editor and exported player render it in an isolated frame. Use the actual implementation's restrictions; do not weaken its sandbox or content security policy.

Make a self-contained graphic using HTML, CSS, and JavaScript. Use inline styles and scripts; keep data inside the code. Prefer native elements, inline SVG geometry, or canvas drawing to remote libraries. A graphic's code may contain inline SVG; image assets elsewhere still use the supported embedded raster formats. Provide understandable labels or text alternatives, visible focus for interactive controls, sufficient contrast, and reduced-motion handling when animating.

Work within the element's available width and height. Use responsive sizing and avoid overflowing text. Choose a meaningful static opening state. Keep animation optional or restrained, and make any demonstration understandable if motion is reduced. Use a graphic only where it explains something; a static chart needs no perpetual animation.

The sandbox permits the graphic's own script, not access to the parent presentation. Do not use parent DOM access, `allow-same-origin`, top navigation, pop-ups, downloads, remote fetches, external fonts, analytics, storage, credentials, or account APIs. Do not add message handlers or protocols that expose the parent. Do not expect a graphic to control slide navigation or speaker state. Use the outer element's reveal number for presentation sequencing. A slide cue can tell the speaker how to operate a prepared demo.

Keep factual data source-backed. Label illustrative or simulated data clearly. Validation checks the project contract; it cannot establish that arbitrary graphic code is correct or looks right. Read generated code, validate and build the project, and inspect the actual frame and exported player when tools allow it. Report graphics that were not rendered or interacted with as unverified.
