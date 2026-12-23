# Inline visual delivery — designMOS standard

## Scope and decision

This is an output policy for tasks whose **authorised deliverable is visual**.
It does not widen the user's scope. A request for a plan, sketch, illustration,
3D view, mockup, prototype, visual comparison or visual design exploration is
visual intent. A diagnosis-only or prompt-only request is not permission to
generate a new image or app. The exact medium the user requested outranks this
preference.

**Inline first:** Make the result visible and useful in the chat before
relying on external files or links, whenever the host can actually do so.
Do not claim a file link, code listing, tool prompt or still image is itself a
working, interactive model. On failure, disclose the limit and provide the
best truthful in-chat visual alternative.

## Match representation to the question

| User's purpose | Preferred chat deliverable |
|---|---|
| Measured floor plan or room shape | Deterministic, labelled 2D polygon or plan; dimensions, scale or units, fixed IDs |
| Explore an already reconstructed space | If supported, rotatable/selectable 3D in-chat model based on the **same** coordinate state; offer top view |
| Compare layouts/materials | Clear, consistent side-by-side visual; interactive switching only if it improves evaluation |
| Experience proposed UI/website | In-chat working preview/prototype if the host supports it; otherwise a truthful static visual |
| Photo/architectural image editing | Use a real image-generation/editing tool under host rules, show its actual output inline |
| Analysis, diagnosis, instructions, code or prompt only | No unsolicited image or interaction |

Use a suitable exposed host capability, such as an interactive visual block
where available. Do not assume a particular component/API exists on another
host. Do not use image generation as a replacement for required source,
measurable geometry, functioning controls or editability. Likewise, do not
turn a static-image request into a web app without need.

## Geometry and evidence

- Preserve one coordinate model for all 2D and 3D views. Reuse measured
  labels, wall IDs, lengths and the same spatial relationships. Keep the
  reconstruction deterministic for dimension-bearing drawings.
- Separate measured/reported dimensions from inferred shape and illustrative
  choices (e.g. wall height, camera, surface colours). Show assumptions next
  to the result, not hidden in a footnote or falsely presented as measured.
- Do not invent doors, windows, structure, openings, services or furniture.
  Mark missing elements as unknown. If geometry cannot be closed or reconciled,
  show the contradiction, not a silently repaired fit.
- An appealing perspective or AI render is not evidence of a measured fit.
  Check polygon closure, dimensional consistency and visible proportions where
  data allow. Do not claim an image generator measured or validated the plan.

## Interaction and accessibility

For interactive in-chat models, when the host allows:
- Start with a useful orientation. Include simple, visible controls for
  rotation or view switching (3D/top), zoom/reset and selection of labelled
  objects when these controls serve the task. Controls must actually work.
- Support touch, mouse and readable use on narrow screens. Avoid overflowing
  toolbars, tiny tap targets, inaccessible instructions or clipped annotations.
- Prefer clear labels and usable contrast over decorative UI. Respect reduced
  motion where applicable; avoid autoplay motion that hinders understanding.
- Show a useful static overview and concise numeric/text information alongside
  advanced interaction when supported. A screen reader or image-disabled
  client should still receive the essential measurements and assumptions.
- Avoid unnecessary heavy dependencies for a simple model. A local HTML export
  can be a useful supplement, not a substitute for the requested chat view.

## Failure and verification

1. Check the live host's actual visualization capabilities before choosing
   an implementation; distinguish a supported tool from a remembered example.
2. Render the requested visual, not merely instructions for generating it.
3. Inspect the actual output when tools permit: geometry, clipping, labels,
   legibility, controls and mobile layout; state what was not tested.
4. If interactive embed is not available or fails, provide a static
   representation **in the chat** and explain the interaction limit.
5. Offer downloads only when useful or requested. Never invent sandbox links.

This standard governs **presentation**, not approvals, building-code compliance,
or changing an approved design. It complements the spatial planning, intent,
preservation and host-boundary references.
