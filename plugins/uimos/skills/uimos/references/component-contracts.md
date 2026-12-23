# Component and transaction contracts

## Contents

- State inventory
- Forms and transactions
- Pattern selection
- Component composition

## State inventory

A component is a contract between an event, application state, perceivable feedback and recovery. uiMOS requires a state map for consequential interactions, scaled to task risk. This is an operational policy, not a universal requirement for formal state machines.

| State | What the person needs | Design decision | Probe |
| --- | --- | --- | --- |
| First use / empty | Why nothing is present; an achievable next action | distinguish no data, no results and missing permission | create an empty account; filter to zero results |
| Ready | What can be done and with what consequence | label actions by outcome, distinguish navigation from mutation | keyboard and speech activation |
| Editing / dirty | Whether work is saved | explicit draft/saved status and unsaved-work handling | navigate away and return |
| Pending | Whether work started and whether another action is safe | honest activity/progress, preserve input | slow network and rapid activation |
| Confirmed success | What actually completed; what happens next | stable confirmation after authoritative acknowledgement | refresh or reopen record |
| Validation error | What failed and how to correct it | preserve valid values; associate errors to fields | submit multiple errors, then correct one |
| Service error / timeout | Whether the action committed | retry only when duplicate effects are controlled | lose response after server completion |
| Offline / queued | Which work is local, queued or synchronized | distinguish local persistence from remote completion | edit offline; reconnect with conflict |
| Permission / session lost | Why access changed and how to continue | retain appropriate work without disclosing protected data | expire session during submission |
| Cancellation / undo | What can still be reversed | truthful time window and recovery semantics | undo at the boundary; repeat |

These are candidate states, not a mandate to render ten screens for a two-state switch. Remove inapplicable states with a reason. Never represent every failure as a generic toast.

## Forms and transactions

Capture only information needed for the user's task or a stated service requirement. Distinguish required from optional fields. Use visible labels, useful instructions before errors, appropriate input types, autofill where suitable, and tolerant formatting with unambiguous normalized review. Keep field values when validation fails. Validation advice and accessible summaries are expanded in the platform chapter. [WEB-026, WEB-028]

For consequential transactions, a review step can expose exactly what will be submitted, whom it affects, material terms, and an editable route back. GOV.UK's check-answers pattern applies this to transactions, with section-level review an option for very large workflows. Do not add a confirmation modal to every harmless action. [VIS-023]

Distinguish disabled, unavailable and forbidden: an unexplained disabled button may hide the condition needed to proceed. Decide whether an enabled action with an explanation, an adjacent status, or a visible requirement is better. This is a design hypothesis to test in context; it is not a blanket ban on disabled controls.

## Pattern selection

| Need | Candidate | Reject or modify when |
| --- | --- | --- |
| A short decision interrupting current work | modal dialog | task needs substantial cross-reference, long navigation or nested dialogs |
| Independent related views | tabs | content must be compared simultaneously or a sequential process is implied |
| Optional detail in a long page | disclosure / accordion | essential instructions or errors become undiscoverable |
| A large set with known lookup terms | search with refinement | users do not know vocabulary; provide browse and examples |
| Comparison of structured records | semantic data table | a card conversion destroys cross-row comparison |
| A set of tasks across sessions in flexible order | task list | tasks require a fixed order; use an appropriate sequence |
| Repeated expert commands | keyboard shortcuts / command palette | essential actions become available only through recall |
| Multi-record editing | selectable rows and batch actions | selection scope across pages is ambiguous |

GOV.UK explicitly limits its task list to evidenced needs for flexible order or multiple sessions and records unresolved research questions about the component. uiMOS should preserve that humility when borrowing a polished system pattern. [VIS-024]

Carbon's table pattern offers sorting, expansion, selection, toolbar and pagination choices. Select them from the user's data task. Clarify whether selection includes visible rows, the current page or all matching results; expose the count and the effect before a destructive batch action. Those last two rules are uiMOS synthesis, not a quoted Carbon mandate. [VIS-025]

## Component composition

Prefer native semantics first; a styled link is still navigation and a button is still an action. Document label, role, state, focus entry/exit, keyboard/pointer behavior, disabled semantics, loading, errors and composition constraints. Reusing a reputable library does not prove that a custom wrapper, slot, portal or virtualized composition preserves accessibility. Check the rendered result.

A functional prototype must have real state transitions for the requested scope. Label mocked data and simulated persistence. Do not claim that a frontend demonstration submits, charges, stores or sends anything unless that behavior actually exists and has been observed.

**Acceptance probe:** complete the primary journey, trigger its most plausible failure, recover without losing appropriate work, and confirm the state after refresh. Record what was observed and what remains simulated.
