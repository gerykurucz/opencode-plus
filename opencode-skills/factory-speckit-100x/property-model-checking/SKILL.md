---
name: property-model-checking
description: Verify business rules, state machines, workflows, permissions, parsers and money flows by explicit-state model checking with the project's own functions. Use for the one thing that must not break, or when tests alone do not prove a rule set holds. Ships assets/property-checker.mjs, a dependency-free Node engine.
metadata:
  converted-from: 100x-engineer-skill-main (skills/100x/references/must-not-break.md + assets/property-checker.mjs)
---

# Property model checking

You cannot test everything. Every project has one thing that, if it breaks, makes people stop using it. For anything with real logic — workflows, permissions, state machines, parsers, protocols, money flows — the hard check is to pull the rules out of the code, state them as properties, and explore every state a small model of the software can reach. The engine in `assets/property-checker.mjs` does the exploration; you supply the model and the properties.

Compiling is not proof. A check that has never failed proves nothing.

## When to use

- The "must not break" thing is logic, not screens: rules that must always hold, invariants, legal transitions.
- Ordinary unit tests cover cases, but you need exhaustive coverage of a small state space.
- After a bug that a test should have caught: encode the missing rule as a property so the next break fails a check.

## Workflow

1. **Name the one thing.** One sentence: "If X is wrong, the user stops using it."
2. **Copy the checker in.** Put `assets/property-checker.mjs` into the project (for example `tests/property-checker.mjs` or `.checks/`). The header comments of the file are the full reference: six property kinds (state, transitions, preconditions, postconditions, invariants, liveness), env knobs (`MAX_STATES`, `MAX_DEPTH`, `MAX_PINS`, `MAX_OFF_MODEL`, `PROGRESS_SECONDS`), and run modes (`node property-checker.mjs [--json]`).
3. **Extract the rules.** When the rules sit inside screen or service code, pull them out first into pure functions that only use their inputs. That is the most useful change in this whole procedure — it makes the rules checkable at all. The checker's transitions call the project's own pure functions, so the model and the code cannot drift silently.
4. **Write the model and properties.** Replace the implementation and model blocks; keep the engine below the `ENGINE` line. State is plain JSON data. Every action gets `pre` (when it may run), `apply` (the project's own function) and `params` (values to try — include zero, a negative, a fraction and a value past each limit; a guard is only checked against a value somebody tried). Write one postcondition clause for each field the step changes, and invariants that must hold in every reachable state.
5. **Run it green.** `node property-checker.mjs` must pass, and the output must say how many states it explored. A run over a model you did not connect to real functions is not evidence.
6. **Show the check can fail.** On a throwaway copy (`mkdir -p /tmp/red && git archive HEAD | tar -x -C /tmp/red`), plant one real defect in the project's own code — change how you round, tighten a limit, drop a guard. The check must fail with a message that names the defect, and you keep that failing output. If it stays green with the defect in, it is not testing the project: fix the check. Never do this in the project itself. When the check lives in the project's test folder, add one test that runs it with a bad input and asserts a non-zero exit, so the next change that breaks the check also fails the test suite.
7. **Fix the cause.** If the failing output is real, fix the cause in the app, not in the check. Never loosen a limit, drop a case or widen a range just to pass. Run again and keep the numbers from before and after.
8. **Report with numbers.** "0 violations across 12,480 explored states, 3 actions, 5 invariants" is a result. "Looks good" is not. Explain what limits the run (state caps, depth) and what it did not cover.

## Rules

- A check that sometimes passes and sometimes fails is a finding. Fix it, or remove the check and say which you did.
- When you cannot run the check on this machine, say what is missing and name the nearest check you did run.
- Sampled results are labeled: the pinned-value check is sampled, not a proof; state what was exhaustive, bounded or sampled.
- Keep the ledger: one row per property with its kind, level (`exhaustive`, `bounded` or `sampled`) and result, so a later run can see what regressed.
