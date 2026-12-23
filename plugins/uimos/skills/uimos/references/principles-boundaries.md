# uiMOS — Principles, heuristics and their limits

Evidence snapshot: 21 October 2026. These principles guide candidate selection; they do not replace measurements. Source IDs resolve in `sources.json`.

## Contents

1. Simplicity and complexity
2. Movement, choice and memory
3. Perception and meaning
4. An operational inspection

## 1. KISS is a decision discipline

Use KISS as uiMOS policy: choose the smallest design that meets the real task, access, safety and maintenance constraints. Count the user's search, interpretation, effort and recovery burden alongside implementation burden. Fewer screens, elements or lines of code are not sufficient evidence of simplicity. Avoid attributing a historical origin for KISS unless it has separately been checked.

Occam's razor concerns parsimony in explanations under competing requirements. The philosophical discussion distinguishes forms of simplicity and questions their justification. Translating it into “remove all visible detail” is an unsupported jump. In design, use a modest analogue: when two mechanisms satisfy the same evidence-backed requirements, prefer the one with fewer unnecessary assumptions and dependencies. [HUM-003]

Tesler's formulation asks who handles an application's irreducible complexity. Use it to inspect displaced work: an easy interface may depend on expensive backstage labour; hiding settings may require users to reconstruct missing context. Do not treat it as a measured physical conservation law or assume complexity is mathematically constant. Requirements and system boundaries can change. [HUM-004]

**Operational card — simplicity audit.** For a proposed removal, list the function being removed, who will now do that work, how often, and the cost of a mistake. Keep the removal only if the full task becomes easier or an explicit trade-off is justified. Test one realistic edge case as well as the common path.

## 2. Movement, choice and memory are different problems

**Fitts.** The original research concerns aimed movements under controlled amplitude and target-tolerance conditions. Apply the mechanism by considering target size, separation, reach and accidental activation. Do not use an uncalibrated formula to predict total form-completion time, comprehension or conversion. Device, posture and task matter. Test the actual hit area and adjacent competing targets on representative input methods. [HUM-005]

**Hick–Hyman.** Hick's opened paper investigates uncertainty in choice-reaction tasks, including an error–speed trade-off. This is not the same task as reading an unfamiliar catalogue, comparing financial products or searching for a known command. Reduce unnecessary decision uncertainty; do not infer a universal maximum menu size. Expertise, grouping, labels and search can change the problem. [HUM-006]

**Choice overload.** The 2010 meta-analysis found a near-zero average with substantial variability. A later analysis examined moderators including task difficulty, choice-set complexity, preference uncertainty and decision goals. Together they oppose a universal “more options are worse” prescription. A corrigendum for the later paper was discovered but could not be read, so exact effect-size claims are withheld. [HUM-007; HUM-030]

**Operational card — choices that remain usable.** For unfamiliar, high-effort comparisons, expose differentiating attributes, sensible grouping and a reversible shortlist. For known-item retrieval, preserve search and predictable ordering. Test correct selection, decision confidence and regret, not only how quickly a button is pressed. Do not delete necessary coverage to improve an isolated time metric.

**Memory.** Cowan's account discusses capacity under specified experimental conditions, including controls on rehearsal and chunking. Neither approximately four chunks nor Miller's earlier seven is a universal navigation limit. The useful design question is what information the task forces users to retain and whether it can remain visible or easily recoverable. [HUM-009]

**Operational card — externalise task state.** Keep selected filters, comparison attributes, entered values and progress available where the next decision depends on them. An expert shortcut may be optional; a task-critical code remembered from another screen should not be the only route. Test the flow after an interruption, not only in one uninterrupted pass.

**Cognitive load.** Cognitive-load theory developed in instructional design; it distinguishes task complexity in relation to expertise from avoidable presentation demands. Its account of germane load changed over time. The reviewed expertise-reversal effect warns that guidance useful to novices can become redundant for knowledgeable learners. [HUM-032] Provide optional examples and staged help when learning is the barrier, then test novice and expert tasks separately. Do not label a visually dense screen “high cognitive load” from appearance alone, or treat all effort as harmful: learning and consequential decisions can require effort.

## 3. Perception does not establish meaning by itself

Gestalt research describes grouping and figure–ground organisation through interacting perceptual cues. Proximity, similarity, common region, continuity and common motion can support hierarchy, but cues can conflict. Their research basis does not turn a particular spacing scale or card arrangement into a universal rule. [HUM-008]

**Operational card — coherent grouping.** Make spatial grouping agree with task grouping. Place labels and errors near their fields, separate unrelated actions and align comparable values. Then inspect the result at narrow widths, zoom and with long content: a relationship that exists only in the ideal desktop screenshot is fragile. Semantic structure must also preserve the relationship when visual layout is unavailable.

Norman distinguishes perceivable signifiers from the possibilities for action that affordances concern. A cue may be deliberate or incidental. For interfaces, ask separately whether an action exists, whether the user can perceive it, and whether the cue accurately predicts what happens. [HUM-010]

**Operational card — make interactivity legible.** A card that resembles a button must have a clear, operable action. A static illustration must not promise controls that do nothing. If a gesture is essential, provide discoverable instruction or an alternative. If a result is asynchronous, show that the action was received and how completion or failure will be communicated. Do not animate unrelated decoration as the sole feedback.

## 4. Use heuristics to find hypotheses, then test them

Nielsen's heuristics supply practical inspection lenses: system status, fit with users' language, control, consistency, prevention, recognition, efficiency, restrained content, recovery and help. A found mismatch is a candidate problem with context and consequence. An expert review alone does not establish how many users fail or whether a redesign solves it. [HUM-011]

For each finding, record the affected task, observed interface evidence, plausible failure mechanism, severity of consequence, smallest change and verification method. Prefer “the save action gives no visible result, so repeated submissions are plausible” to “this violates UX law.” If no failure mechanism can be articulated, label the observation as a visual preference.

Do not use names such as Jakob's law, aesthetic–usability effect, peak–end rule, Zeigarnik effect, Von Restorff effect, serial-position effect, Parkinson's law, Pareto principle or Doherty threshold as automatic approval criteria. Some name empirical phenomena; others are practitioner heuristics or management aphorisms. uiMOS must verify the relevant source and boundary before making a load-bearing claim. A remembered name is an index to a question, not evidence.

