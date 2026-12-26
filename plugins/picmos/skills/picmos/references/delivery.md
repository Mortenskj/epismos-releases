# Image delivery and series

## Individual outputs are not a contact sheet

For a series, preserve a row per requested motif: stable row ID, subject/action,
shared style rules, source per row, aspect, count and output requirement. Reuse good
assets; crop only when permitted; generate missing content; replace approved assets
only with an explicit replacement mandate. No automatic redesign of the whole family.
Do not let a previous tomato output become the subject of a later lemon order.

Use actual native calls within the available host contract; keep each next task's motif
unambiguous. Do not invent a quota, create an unsolicited grid, silently repeat a wrong
motif or claim N files from one contact sheet. A collage is valid when requested as one
artifact. Honour stated counts; disclose actual execution shortfall rather than relabel
an incomplete batch. Stop at a real tool/budget boundary, not an assumed limit.

`scripts/series.py` organizes optional orders. Its declaration-only coverage function
counts declared files; `series_file_coverage` separately reads actual image files.
Neither route produces images or visually checks motif/panels.
The same declared file used twice is not two independent outputs. Neither successful
counting nor a matching filename proves that the intended motif was generated.

## Recipient comes first

Check actual format, dimensions, transparency and intended use against the receiving
contract. Keep generated original and delivery derivative distinct. A requested 3840×2160
master is not measured merely because the prompt asked for those pixels. A deterministic
resize is an explicit derivative, not native detail. Preserve crop and aspect locks.

Exact copy and approved logos should use the real supplied content/master and a
structured or hybrid route where necessary. Never invent spelling or silently substitute
a font or redraw an approved mark. Do not redistribute font files. Native raster text
requires actual reading; correct-looking text is not editable typography.

Print readiness depends on the recipient's actual requirements, not a default DPI label,
bleed, profile or PDF/X flavour. Separate created, specified and validated properties.

A raster image embedded inside an SVG remains raster content. Claim editable vector
geometry only after inspecting actual paths/shapes and text handling. Exact wording
must be checked against the supplied copy; a file extension or successful export is
not proof. Show only the remaining limitation that affects the receiver.

## Measure the delivered bytes

Optional `scripts/inspect_image.py` reads real files without altering them. It reports
format, dimensions, frame count, mode, orientation, ICC presence, hash and alpha-pixel
counts. An alpha channel alone does not establish useful transparency; an entirely empty
transparent image also fails a required-transparency check. Palette transparency is
counted as actual transparency, not misreported as a literal alpha channel. A checkerboard
painted into opaque RGB cannot pass by appearance alone. The script does not inspect
subject accuracy, panels, text, identity, true detail, profile validity or aesthetic quality.
Its static-image gate and local resource limits do not define universal delivery rules.
If an animation or larger file is requested, choose a suitable authorized inspection route.

## Crop instead of regenerate when crop is the actual job

For supplied, authorized source bytes, `crop.py` can plan the largest exact-ratio integer
crop that contains all supplied keep-boxes. Boxes are half-open stored-pixel coordinates:
[left, top, right, bottom]. The caller must inspect and bind them to the actual source;
they are not automatic object detection. A focal point is a preference, not a lock.
If no crop fits, return that conflict rather than cut protected content or silently
outpaint. Generative reframing is a different operation and needs its own scope.

`plan_slots` keeps each slot's ratio, crop and target resolution separate. FEASIBLE does
not imply enough native pixels: exact output, required downsampling and insufficient
source resolution have separate statuses. A crop creates no detail. The optional file
operation supports bounded static PNGs and writes a new derivative without resampling;
source SHA binding can prevent a stale-source application. Its read-back proves the
chosen stored-pixel crop, not aesthetic framing or copy-safe image content.

The dimensions check passes only when stored and EXIF-derived display dimensions both match. These helpers
never silently rotate or remove a material orientation mismatch to make a crop pass.
Use actual receiving requirements; no crop, scale, reformat or asset placement follows
merely from a slot plan.

For a consequential PNG series delivery, optional `series_file_coverage` reads actual
files and detects renamed copies or decoded-pixel duplicates despite metadata changes.
Explicit content reuse may be allowed and is disclosed. Different file or pixel hashes
do not prove different subjects, visual coherence or distinct creative directions.
