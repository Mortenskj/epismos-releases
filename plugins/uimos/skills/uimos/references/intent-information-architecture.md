# uiMOS — Intent, tasks, information architecture and content

Evidence snapshot: 21 October 2026. Source IDs resolve in `sources.json`. The named sources support the stated foundations. The operational cards are uiMOS synthesis and must be tested in the product context; they are not measured claims about a particular audience.

## Contents

1. Intent contract
2. From request to observable outcome
3. Information architecture and navigation
4. Content and recovery
5. Patterns and counterexamples

## 1. Build an intent contract before selecting a style

Separate **the request** (what the stakeholder asks to build), **the user outcome** (what someone must accomplish), **the proposed mechanism** (how the interface might help), and **the business outcome** (why the organisation funds it). Agreement among these is a hypothesis to check. A request for a dashboard may conceal a need to decide which case requires action; a request for animation may express a need for orientation, feedback, atmosphere or differentiation. Do not silently choose which meaning applies.

GOV.UK's guidance defines user needs around the outcome and problem, grounded in research rather than a prescribed implementation. It also includes people who operate or support the service. This is useful beyond government as a design discipline, although the guidance is not experimental proof of a commercial result. [HUM-001]

Record a short contract:

```yaml
actor: whose task is being supported
situation: trigger, environment, device, interruption and time pressure
desired_outcome: externally observable completion or decision
current_workaround: what the person currently does
constraint: what cannot be removed by interface styling
failure_cost: consequence of error, delay or accidental action
evidence: observed | reported | inferred | assumed
success_test: task and criterion that could reject this proposal
```

Leave missing evidence unknown. Do not invent interview quotations, personas, emotional needs, conversion rates or user preferences. For a reversible concept, state the working assumption and proceed. For a costly architectural fork, ask only the missing question that would change the design.

## 2. Use job stories as a framing tool

A job story connects circumstance, motivation and desired progress. Klement's account illustrates how a team traced interface elements to the uncertainty a transaction created. Treat this as a practical framing method and case, not as proof that demographic differences never matter or that the proposed motivation is correct. [HUM-002]

**Operational card — intent traceability.** Give each major component a job. A case queue might support locating urgent work; a detail panel supports checking the record; a revision history supports understanding changes. If a component has no task, communication, brand or accessibility function, remove it or articulate its hypothesis. A decorative image may have a valid brand function without being mislabelled task functionality. A visually compelling static panel does not implement a workflow merely because it resembles an application.

**Test:** Ask a likely user to complete the primary task using realistic data. Observe completion, wrong turns, missing information and recovery. A stakeholder saying that the screen looks professional answers a different question.

**Counterexample:** In an expert monitoring workspace, a dense overview may reduce comparison and context-switching costs. Do not replace it with a sparse sequence of cards solely because the latter looks simpler.

## 3. Organise information around decisions and retrieval

Model the main objects, their states and the relationships users must understand before choosing navigation. Identify whether the work is predominantly finding a known item, exploring alternatives, comparing records, monitoring changes or completing a transaction. The same content inventory can need different entry paths for these tasks.

Information-foraging research provides a mechanism for why labels and surrounding content matter: people can use a link's semantic relevance to their goal as a cue. The opened SNIF-ACT paper modelled unfamiliar tasks and reported a small empirical sample. It supports taking information scent seriously; it does not establish universal click predictions for modern products. [HUM-012]

**Operational card — label before decoration.** Write destination labels that reveal the subject or action. Replace vague labels when the target is known. Keep item names, action verbs and status labels consistent across navigation, page headings, notifications and search results. A polished icon cannot rescue an unknown category name.

Card sorting helps discover grouping hypotheses. The method has limitations: isolated items omit contextual cues and do not establish the full path a user will take. Follow candidate structures with task-based retrieval tests rather than treating a tidy dendrogram as a finished architecture. [HUM-013]

**Operational card — navigation evidence.** Start with a content inventory and likely tasks. Test proposed labels without visual styling when label comprehension is the uncertain part. Then test the full prototype, including search, back navigation and deep links. Preserve meaningful alternative paths where they support different legitimate intents. Measure successful retrieval and correction of wrong paths; do not optimise only the number of categories.

## 4. Design content as part of interaction

For each consequential action, specify what the interface must communicate before, during and after execution. Name the object, scope and result: “Delete draft” carries more useful meaning than “Proceed.” Where an action has consequences, show them at the decision point. Where a task can fail, define the recovery copy while designing the flow, not after implementation.

GOV.UK's check-answers pattern places review before completion for small and medium transactions and recommends testing section-level review in larger ones. The lesson is a conditional pattern: a review step can be worthwhile when checking and correction matter, even though it adds an interaction. [HUM-014]

**Operational card — useful friction.** Add a review boundary for an irreversible, expensive or hard-to-detect mistake. Keep the review specific: changed values, destination, amount or scope. Provide a direct correction route. Remove the boundary when it only repeats information users have already verified and the action is easy to undo. Test error prevention and unnecessary delay separately.

**Operational card — recoverable progress.** Specify the saved state, unsaved state, retry state, conflict state and return path. Reopening a task should reveal what remains, what changed and whether a previous action succeeded. An error message is incomplete if it identifies a problem but provides no feasible next action.

## 5. Decide with competing explanations

If users abandon a form, plausible explanations include confusing labels, missing documents, ineligibility, privacy concerns, price, an unavailable service or successful completion through another channel. Analytics alone rarely establish which explanation applies. Choose an observation or test that distinguishes the highest-impact alternatives before redesigning the visual layer.

The smallest sufficient redesign might be better terminology, a saved draft, an eligibility explanation or a reliable receipt. It might also require a different service process. uiMOS must retain that possibility: a UI improvement cannot compensate for a transaction the organisation cannot actually fulfil.

