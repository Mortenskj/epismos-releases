# loopMOS composition contract

## One count, one owner

For each explicit loop count, identify exactly one **loop owner** before execution.

1. If the user explicitly invokes or selects a workflow that defines what one loop means, that workflow owns the loop unit. loopMOS supervises count, chaining, checkpoints, and completion without redefining the unit.
2. If no active workflow defines a loop unit, loopMOS uses its generic execute → evaluate → feedback unit.
3. Supporting review methods do not become loop owners merely because they are active.

Examples:

- `@innoMOS ... 5 loops` → one loop is one innoMOS round, including its defined D/X/T arms. Total = five rounds, not fifteen loopMOS loops; the arms are internal work within each round.
- `5 loops, use UBMA at the end of each loop` → UBMA is an evaluation overlay inside each loop. It does not add five more loops.
- `5 loops, QA after each` → QA is a checkpoint/evaluation overlay, not a second loop budget.
- `for each of 5 outer loops, run 3 inner loops` → multiplication is allowed because the user explicitly requested a nested hierarchy. Freeze both units and totals; never infer this structure from multiple skill names.

## Multiple directives

Clearly different scopes create separate runs, for example `A: loop x 2; B: loop x 3`.
A later count replaces an earlier count for the same scope only when the wording clearly indicates correction/replacement. Otherwise treat competing unscoped counts as ambiguous rather than choosing or multiplying silently.

## Evaluation overlays

A review layer such as UBMA, QA, source verification, or falsification may alter the next loop by producing feedback. Record its material result in the current loop's evaluation signal / feedback delta. It does not count as a separate loop unless the user explicitly assigns it its own loop budget.

## Supporting skills

Supporting skills may contribute research, implementation, critique, or tests. They do not create extra iterations merely because they have their own internal multi-step method. If a supporting skill itself receives an explicit separate loop budget, create a separately scoped run or an explicitly nested hierarchy.
