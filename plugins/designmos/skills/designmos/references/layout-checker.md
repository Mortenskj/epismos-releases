# Optional check of explicit envelopes

When actual file/Python access exists and numeric geometry is supplied, read and
use [check_layout.py](../scripts/check_layout.py) to check declared item presence
and selected axis-aligned envelopes. Without a runtime, apply the functional
review manually and state the limit. Do not ask the user to install Python for
an ordinary conceptual plan. Never treat this helper as a native host hook.

Run `python check_layout.py input.json` using the resolved script path. It reads
one UTF-8 JSON file, writes only to stdout, uses no network or external packages,
and does not execute input. Exit 0=PASS, 1=FAIL, 2=INVALID, 3=UNKNOWN.

Input has `schema_version: 1`, `units: "m"`, a shared `frame` description,
`room`, `items`, `required_ids` and `non_overlap_pairs`. `room` is the inside of
the room in the same `[x_min,...,z_max]` form. Every item with bounds must stay
inside it, so a run of cabinets longer than its wall gives FAIL. Without `room`
the result is UNKNOWN, never PASS. Set `may_cross_room: true` only on something
that really passes the wall line, such as a window or a door that opens outward. Each item contains a stable `id`,
source locator, `certainty` (measured/user-reported/assumed/unknown; use user-reported for a
size the user gave you) and `bounds` as
`[x_min,y_min,z_min,x_max,y_max,z_max]`, or null when unknown. Coordinates are
in metres. Provide bodies, open doors/drawers and protected zones as separate
IDs, then name only relevant non-overlap pairs. Boxes may touch faces without
overlapping. Build a conservative enclosing box for rotated/swept geometry and
label that approximation; the helper does not derive one for you.

A PASS applies only to supplied measured or user-reported envelopes and listed checks. The
source and measurement status are caller declarations. Missing/assumed geometry
produces UNKNOWN; an empty set of constraints cannot establish fit. A required object with unknown/assumed geometry also prevents aggregate PASS,
even when it has no listed pair. Required-object presence alone never checks
all of its interactions. Bounds must be supplied explicitly, with null for
unknown geometry. Text must contain valid Unicode scalar characters. Coordinates
must fit finite floating-point range; extreme integer magnitudes are rejected.
A protected window aperture should include its actual height, so a low counter and a tall
cabinet are not conflated. Do not omit an inconvenient pair to get a PASS.

This helper does not evaluate full room feasibility, all collisions, actual
circulation, reachable storage, structural work, installation tolerances,
ventilation, daylight or legal compliance. Recheck those through the relevant
functional workflow and authoritative sources.
