# Presentation: useful answer first

A text cue, not a native control, proof of loading or runtime measurement. The user's language
and strict output constraints win. No image, color, emoji, dashboard or extra model call is needed.
Ordinary Check stays at most two logical lines (native clients may wrap them visually).

## Match the actual state

- RECOMMENDED: a specific supported target has been selected for a task. State the task reason
  and evidence basis. Unknown CURRENT does not replace that recommendation.
- PROVISIONAL: a concrete candidate is supported only by generic docs/catalog or a supplied
  report whose applicability is not established. State the missing availability confirmation;
  do not imply the account has it or that a switch happened.
- TARGET UNRESOLVED: exact target/options are genuinely missing. Give the needed capability
  and ONE relevant read/UI step. Do not render MODEL: current chat / EFFORT: UNKNOWN as a pick.
- DIRECT TOOL: existing deterministic work is adequate; omit model and effort instead of
  filling them with guessed or irrelevant values.
- Run result: use COMPLETED only for accepted output backed by actual execution evidence.
  Otherwise show PARTIAL or HANDOFF and the unmet condition. Surface requested, resolved and
  observed settings separately when material; absence of telemetry is not a successful switch.

Selection basis HEURISTIC / OBSERVED / LOCALLY_CALIBRATED describes the decision evidence,
not availability, entitlement, output acceptance or runtime visibility. Keep these axes separate.
Do not add all state fields to every small answer. An explicit “why?” or Diagnose can expand.
For strict JSON/code-only tasks, omit the cue altogether rather than corrupting the output.

## Examples — fictional labels, not live recommendations

Known target, unknown running model:
`◈ modelMOS · ANBEFALET | MODEL: demo-model | EFFORT: medium`
`Direkte arbejde — afgrænset tekstkontrol. GRUNDLAG: vurdering; aktuel model ikke observeret.`

No target catalog:
`◈ modelMOS · MODELVALG UAFKLARET`
`Behov: let tekstmodel. Bekræft de tilgængelige valg i dette miljøs modelmenu; ingen model er skiftet.`

Deterministic work:
`◈ modelMOS · DIREKTE VÆRKTØJ`
`Brug den eksisterende JSON-parser; ekstra modelkald giver ikke en nødvendig kontrol.`

Advice about the NEXT task is not a claim about the CURRENT turn. A contextual reason such
as avoiding duplicate context can support direct completion, but does not establish the cost
or adequacy of an unidentified current model. Do not fabricate a numeric confidence or savings.

## Automatic work

Use AUTO only when the route is actually authorized and selected, not as a spawn receipt.
A compact run explanation may show `AUTO | ROUTE: DIRECT/ADVISOR/DELEGATE | GAIN: ESTIMATED/LOCALLY_SUPPORTED/UNKNOWN`.
Keep model/effort per role explicit where supported; unavailable Advisor effort is not inferred
from executor effort. After execution use actual IDs and observations. An estimated saving is
not measured. Report comparative token savings only against measured matched whole-task data.
No hidden review trace is needed; reveal the decision, material uncertainty and actual usage.

## Handoff

Put recommendation/status above the copyable prompt; exclude it from quoted source data.
The prompt carries objective, minimum required input/source references, acceptance and actual
bounds. It may request a profile but cannot set the receiver's model merely by naming it.
Instruct the receiver to verify its configuration only if that affects the requested execution.
Do not copy the entire conversation or include private source bodies unnecessarily.

## Diagnostic response

Answer the failed layer: distribution/version, selection/read evidence, configuration,
target choice, dispatch or output quality. Quote only the decisive observed fields. A screenshot
of a badge does not prove or disprove loading. The installed version may differ from a cached
session or local candidate; report those as separate observations rather than forcing agreement.
