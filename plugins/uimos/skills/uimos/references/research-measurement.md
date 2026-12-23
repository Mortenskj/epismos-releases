# uiMOS — Research, evaluation and measurement

Evidence snapshot: 21 October 2026. Keep research execution, source support and product outcomes separate. This module supplies an evidence plan; it does not claim that uiMOS has tested any user's actual product.

## Contents

1. Match method to uncertainty
2. Sampling and task design
3. Metrics and experiments
4. Evidence records and stopping

## 1. Choose the question before the method

| Uncertainty | Useful approach | What it cannot establish alone |
| --- | --- | --- |
| What circumstances and problems matter? | Interviews and contextual observation | Population prevalence or causal impact |
| Can people find the required information? | Retrieval tasks on labels and full prototype | Long-term adoption |
| Can the flow be completed and recovered? | Observed usability tasks | Commercial effect across all users |
| How do users evaluate the experience? | A suitable questionnaire after use | Objective task success |
| Did a deployed change cause an outcome? | Valid controlled experiment where feasible | Why every person responded as they did |
| Who is missing from the evidence? | Recruitment and context audit | Their needs without contacting or observing them |

In-depth interviews can uncover circumstances, experienced problems and explanations. Prefer recent concrete episodes to abstract requests for future features. Keep an account reported by a participant distinct from behaviour directly observed; use follow-up observation when that difference could change the decision. [HUM-016]

AI-generated personas, simulated interviews and synthetic usability walkthroughs are useful hypothesis-generation artefacts. They do not constitute human-participant evidence. Record them as model output, never as research sessions or representative quotations. Several models agreeing does not supply the missing observation.

## 2. Recruit and test for the claim you intend to make

GOV.UK recommends actual or likely users, including people with disabilities, limited digital skills or other support needs. Recruit for differences material to the task; colleagues and existing enthusiastic customers may omit important users. A purposefully varied qualitative sample does not become a representative survey merely because it includes several groups. [HUM-023]

Design test tasks as realistic goals without teaching the route. Define beforehand what counts as independent success, assisted success, failure and a critical error. Record facilitator intervention. If thinking aloud changes task timing, avoid treating those timings as natural production behaviour. [HUM-024]

**Operational card — failure-first task set.** Include the main task, a realistic correction and one important exception. Examples include changing a previous answer, resuming interrupted work or recovering after an unsuccessful submission. Use plausible data and content lengths. Do not expose real personal data merely to increase realism; the research environment must have an appropriate, authorised data-handling plan.

There is no universal “five users are enough” rule. Faulkner's study tested sixty people and found substantial variability when sampling groups of five. The result supports treating issue discovery as uncertain, not treating its observed percentages as constants for another study. [HUM-025]

As an illustrative calculation, if one issue independently affects 10% of target users with constant probability, observing five users gives `1 - 0.9^5 = 0.40951`, or about a 41% chance of seeing it at least once. These assumptions are simplistic and the input is hypothetical. The calculation explains why small studies can miss uncommon important failures; it is not a sample-size recommendation.

## 3. Measure outcomes with guardrails

HEART identifies dimensions such as happiness, engagement, adoption, retention and task success, alongside a goals–signals–metrics process. Choose dimensions relevant to the service. A short successful visit can be a good outcome, and more engagement can be unwanted. Begin with the goal, identify observable signals and then define the measure and denominator. [HUM-027]

**Operational card — a metric contract.** State the target population, task, observation window, denominator, data exclusions, primary outcome and failure guardrails before collecting results. For a form, a suitable contract might consider correct completion, unrecoverable data loss, support escalation and time spent correcting errors. These are proposed measures; choose thresholds from the product's needs and baseline rather than inventing industry benchmarks.

SUS is a questionnaire of perceived usability. Brooke explains that its transformed 0–100 score is not a percentage. Use the intended scoring method and an appropriate translation; do not report a score as the percentage of satisfied users, a task-completion rate or a guarantee that accessibility requirements were met. [HUM-026]

Controlled experiments can help estimate causal effects, but the opened account of large-scale experimentation describes threats including false positives and interactions. uiMOS should require a coherent randomisation unit, trustworthy logging, sufficient sensitivity and an analysis plan. Predefine the primary metric, practical effect of interest and stopping rule; check assignment or instrumentation failures before interpreting a winner. [HUM-028]

**Operational card — low-traffic decisions.** If an experiment cannot answer the question with available traffic, use task observation, prototype comparisons and existing behavioural evidence to make a bounded decision. Label the inference honestly. Do not run an underpowered experiment indefinitely, or claim equivalence because a result failed to reach significance. The required evidence strength depends on the consequence and reversibility of the change.

## 4. Keep findings reproducible and useful

Use this record for an actionable finding:

```yaml
finding_id: stable identifier
task_and_context: where the issue occurs
observation: what was actually seen or measured
evidence_locator: session, source, screenshot or test output
interpretation: proposed mechanism
rival_explanation: strongest plausible alternative
consequence: effect on outcome and affected people
change: smallest justified intervention
check: what could show the change failed
status: confirmed | partly_supported | refuted | unknown | unverified
```

Store identifying participant information separately from ordinary design notes. Preserve the difference between a research observation, a participant suggestion, a team decision and an AI inference. If a user says they want fewer steps, investigate the experienced burden; the correct design may remove a step, improve feedback, preserve entered information or explain why an action is necessary.

Stop when the evidence supports the next decision at its actual consequence level, no material contradiction remains and another study is unlikely to change that decision. Keep a visible remaining-unknowns list. “No problem observed in these tasks with these participants” is a valid statement. “The interface is universally intuitive” is not.
