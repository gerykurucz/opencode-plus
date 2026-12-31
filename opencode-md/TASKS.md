# Tasks: <FEATURE_NAME>

<!-- Universal task-list template · opencode-plus/opencode-md
     Derived from SPEC.md — the spec is the contract, this is the execution
     checklist. Keep SPEC.md and this file in sync: scope change → update
     the spec first, then re-derive tasks. Repos with several features
     keep one TASKS.md next to its SPEC.md (e.g. specs/<feature>/tasks.md).
     Conventions:
       - One task ≈ one focused change (commit/PR-sized where the repo
         uses them). Split big ones.
       - Ordered by dependency: complete top-to-bottom unless noted.
       - Every task names its verification. Check off ONLY when it passes.
       - Blocked? Move it to "Blocked" with the decision needed — don't
         quietly skip it. -->

Spec: <SPEC.md link> · Roadmap milestone: <link> · Issue(s): <links>

## Definition of done (every task)

- [ ] Implemented as specified (no scope creep; adjacent code untouched)
- [ ] Verification command/assertion passes (named per task below)
- [ ] Tests added/updated where behavior changed; no existing check weakened
- [ ] Docs/specs updated if behavior or contracts changed

## Phase 0 — Baseline and reproduction

Establish green before, red after (for bugs) — know your starting point.

- [ ] T000 Run existing relevant checks and record result (`<TEST_CMD>`)
- [ ] T001 Reproduce the problem with a failing test or script (`<path>`)
  - Verify: fails for the expected reason before the fix

## Phase 1 — <first slice: smallest end-to-end path>

- [ ] T010 <Imperative task: e.g. "Add `<thing>` to `<file/component>`">
  - Files: `<paths touched>` · Depends: T001 · Spec: R1, AC1
  - Verify: `<TEST_ONE_CMD>` passes; <manual assertion if any>
- [ ] T011 <task>
  - Files: `<paths>` · Depends: T010
  - Verify: `<cmd>`

## Phase 2 — <completion: remaining behavior, edge cases, hardening>

- [ ] T020 <task> · Verify: `<cmd>`
- [ ] T021 <task> · Verify: `<cmd>`

## Phase 3 — Docs and delivery

- [ ] T030 Update <ARCHITECTURE.md §x / README / behavior docs> for new behavior
- [ ] T031 Run full gate (`<FULL_GATE_CMD>`, if defined) and record output in the change description
- [ ] T032 Tick acceptance criteria in SPEC.md §8 with evidence links

## Blocked / decisions needed

| Task | Blocker | Decision needed from | Since |
|---|---|---|---|
| <T0xx> | <what is unclear/blocking> | <owner> | <date> |

## Progress log

<!-- Append-only. Evidence over activity. -->

| Date | Task(s) | Evidence (commit/PR/command output) |
|---|---|---|
| <YYYY-MM-DD> | T000–T001 | <commit/PR link or command-output summary> |
