# Spatial planning before visualisation

Editorial designMOS procedure. Source of the idea: June Chow and Tianyu Xu,
*50 Claude Use Cases for Architects* (June 2026), case 16:
movement layers, typed adjacency, conflict points and alternative strategies.
This is an adaptation for practical room decisions, not the book's own text or a
certified planning service.

## 1. Reconstruct the actual room

Inspect the available photographs, video frames, drawings and user corrections.
Connect views through shared anchors before drawing the room. Assign stable
IDs to walls, openings, fixed services, appliances and retained objects. State
an origin and orientation; left/right in one photograph is not a room coordinate.
Record unseen segments as unknown. Never fill an unseen wall from symmetry.

| ID | Element | Source / observation | Position and size | Status |
|---|---|---|---|---|
| W1 | First wall | Photo/frame/drawing ID | Measured or unknown | Observed / user-reported / assumed |
| O1 | Window or doorway | Source ID | Sill, opening and operation if known | As supported |
| A1 | Retained appliance | Source and user constraint | Body plus door/drawer envelope | As supported |

Use a contact sheet or annotated plan when it resolves ambiguity. A traced or
generated diagram is derived evidence, not an independent source. If sources
conflict, keep both claims and ask only the measurement or view that resolves
the material conflict. Prefer an actual supplied measurement over an estimated
photo scale; record its units, reference and uncertainty. Do not infer dimensions
from a familiar-looking appliance or tile unless clearly labelled as an estimate.

## 2. Carry the room state across every view

Maintain one geometry/state record for all options. Separate fixed, movable,
removed and proposed elements. Each variant is a delta to that state; a camera
change must not move an appliance, add a window or change wall connectivity.

For a request to see the whole room, choose views whose combined coverage shows
every relevant wall, opening, junction and retained appliance. Include a readable
top plan and targeted elevation/corner views where useful. A panorama or attractive
single perspective alone does not prove complete coverage. List any unseen item;
do not declare it present because it was in the prompt. Keep object IDs consistent
between the plan, view labels, alternatives and written explanation.

## 3. Preserve the decision boundary

Treat functional priorities and light/open-space constraints as part of the
layout, not styling notes. Keep window apertures, opening leaves and required
passages clear. A counter below a window requires a compatible sill and opening
height; clearance is unknown when those measurements are missing. Unblocked
windows are a qualitative daylight proxy, not a lux or daylight-factor result.

If the user wants a tall storage wall, explore consolidation there while testing
the resulting loss of worktop and local light. Do not replace every wall with
storage merely to maximise the gross cabinet count. Corner treatment, usable
storage, continuous preparation area and operation of doors remain part of fit.

Before a dimensioned or purchase-ready recommendation, verify critical wall
lengths, opening/sill heights, appliance specifications and service locations.
Before that, provide a conceptual arrangement with a short targeted measure list.
Do not turn unknown construction, ventilation or structure into an approval.

## Output

Before recommending a layout, run [the functional review](functional-review.md).
Use its relevant scenarios and compare alternatives against the same constraints.

For a requested visual plan, apply [inline visual delivery](inline-visualization.md):
show a source-faithful, labelled plan in the chat and, when the host supports it
and the task benefits, an interactive 3D view built from the same coordinates.
A downloadable file is a secondary deliverable, not the only view. Keep
measurements distinct from illustrative wall heights and missing openings.

Show the best-supported arrangement, its practical rationale and the decisive
trade-off. Include the evidence/unknowns and views needed to assess it. When the
user asks for a plan first, deliver that plan before producing decorative imagery.
