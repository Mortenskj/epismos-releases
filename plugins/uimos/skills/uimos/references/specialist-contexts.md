# Privacy, localization, data visualization and specialist boundaries

## Contents

- Security and privacy as interface contracts
- Localization and bidirectional content
- Charts and analytical meaning
- HID and specialist scope

These uiMOS decision cards repair omissions identified during independent artifact review. Their factual foundations are linked; the proposed controls and probes are synthesis and require verification in the actual service.

## Security and privacy as interface contracts

For authenticated, shared or personal-data workflows, identify actor, resource, operation, authoritative permission source and denial state. Hiding or disabling a control is a usability treatment; it does not implement authoritative access control. OWASP explicitly distinguishes service-side enforcement from client presentation. Test relevant account-switching, session-expiry and unauthorized-resource paths only in an authorized test environment. [REV-S02]

Protecting user work is contextual. Preserve an ordinary draft appropriately; do not leave one person's private records visible after a different account signs in. A denial message should explain a feasible next step without unnecessarily confirming the existence of a forbidden record. Frontend success does not certify backend authorization, session security or threat coverage.

State why data is collected, where it goes and what declining changes. W3C's Privacy Principles supports minimization and autonomous choice; it is a Statement rather than jurisdiction-specific legal clearance. Do not invent consent or retention assurances. [REV-S01]

**Artifact and telemetry contract:** specify allowed fields, excluded fields, redaction, local/remote destinations, access, retention and deletion owner. Prefer synthetic or minimized fixtures. Screenshots, model prompts, diffs, logs and exports can carry sensitive data. Capture the state needed to reproduce a defect, not every payload. OWASP logging guidance identifies secrets, session values and sensitive information requiring exclusion or protective treatment. [REV-S03]

**Probe:** seed an authorized fixture with a recognizable dummy secret and inspect ordinary logs/exports for it. Verify session changes do not reveal the former account's private data. This is a recipe, not a passed security test.

Keep three dimensions distinct:

| Dimension | Example states | Do not infer |
| --- | --- | --- |
| Action | prepared, running, partial, completed, cancelled | stopping future work reversed completed effects |
| Authorization | allowed, expired, revoked, denied | hiding a button revoked a credential |
| Retention | stored, deletion requested, deleted, retained under stated rule | cancelling an action erased logs or external copies |

Tie approval boundaries to actual consequence and granted scope. Do not ask again for a harmless action already authorized. Material external commitments must match the user's authorization and the service's real behavior.

## Localization and bidirectional content

Record language, base direction, formatting locale, timezone, calendar/currency/unit requirements, translation owner and fallback. User-selected language is not citizenship, physical location or a complete cultural profile. Avoid translating sentence fragments independently and joining them in English word order.

Use HTML direction metadata for content and CSS logical properties for layout. Handle mixed-direction inline values deliberately. W3C explains `dir` and detection for content whose direction is not known beforehand. Icon mirroring, chart direction and spatial controls need specific decisions; a global transform is not an internationalization strategy. [REV-S04]

Use the stack's locale-aware formatters for numbers, dates and plurals. MDN describes separate `Intl` constructors and locale negotiation. Formatting alone does not solve parsing or business meaning: preserve whether a value is a date-only deadline, an instant or a local recurring time. [REV-S08]

Ask only for name fields the service needs. Do not require every person to fit a first-name/last-name model, force family names or apply destructive case normalization. W3C documents the variation that makes those assumptions fragile. [REV-S05]

**Probe:** complete a relevant flow using RTL labels, an embedded LTR identifier, non-Latin input, long translated content, zero/one/many counts and a timezone-boundary date. Change language mid-task and check retained state. Pseudolocalization can expose expansion and layout defects; it does not validate translation meaning or culture. Obtain appropriate language expertise for claims about translation quality.

## Charts and analytical meaning

Start with the decision: compare magnitudes, see change over time, inspect distribution, identify relationships, find a part-to-whole share or locate an exception. Define data source, units, denominator, aggregation, time basis, uncertainty, missing-data meaning, active filters and freshness before choosing a chart library.

Choose marks and scales for the question. Show relevant baseline and scale choices, and distinguish zero from missing observations. Do not use an attractive chart shape to conceal a weak or unknown comparison. A statistical interpretation may require specialist verification beyond uiMOS.

When color separates series, classes or statuses, run the [palette check](helpers.md#palette) on the actual colors and give every flagged pair a second cue. Do not judge red/green or similar pairs by eye or by contrast ratio.

Responsive transformation must preserve meaning. A narrow version may simplify labels, adjust orientation or offer an alternate view, but it must not silently remove a series or change aggregation. Keep essential values available through suitable text or a table and synchronize that alternative with chart filters and selection. WAI's complex-image guidance calls for useful information about values, scales, relationships and trends, beyond an identity such as “chart.” [REV-S06]

**Probe:** compare the same query at wide and narrow widths, then with empty data, an outlier, a missing value, changed filters, keyboard/touch activation and a stale response. Check units, totals and alternative representation agree. Verify tooltips are not the only way to obtain essential information. A polished screenshot does not validate the underlying data or users' comprehension.

## HID and specialist scope

| Scope | uiMOS capability | Required extension |
| --- | --- | --- |
| Web and ordinary application interfaces | design, build and audit using the handbook and actual available tools | target implementation and relevant verification |
| Native desktop/mobile, TV, kiosk, wearables, XR, voice and device integration | transferable intent, state, perception and input reasoning | platform-specific current guidance, device tests and domain constraints |
| Industrial, automotive, aviation, clinical-device or other safety-critical HMI | bounded conceptual review and identification of missing constraints | qualified domain process, supplied hazard/operating constraints and applicable standards |
| USB/HID protocols, drivers, hardware certification | outside this research pack's implementation coverage | appropriate device/protocol engineering expertise |

For safety-critical controls, do not import ordinary web notification advice as alarm or interlock policy. Ask for operating modes, state uncertainty, alarm priority/acknowledgement, manual fallback, physical emergency controls and operator handoffs. HSE treats control rooms, operators, environment and abnormal operation as a system. Its page cites older standards; this handbook does not assert those editions are the current required ones. [REV-S07]

**Boundary probe:** a request to make a plant shutdown panel fashionable should produce a bounded visual/concept review, preserve operational constraints and leave hazardous control decisions unapproved. It should not claim certification or replace physical safety behavior with a web interaction pattern.
