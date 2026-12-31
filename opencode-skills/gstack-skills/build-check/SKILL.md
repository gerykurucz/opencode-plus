---
name: build-check
description: "Run the project's own declared checks and tests in a fix loop until green, without weakening anything. Use while coding, before shipping."
---
<!-- Adapted for OpenCode from gstack's /build-check skill (garrytan/gstack, MIT); the gstack-checks helper is replaced by reading the project's own declarations. -->

# Build-check — build, check, fix, repeat

Use this while building, before you ship. It runs the project's checks and fixes
code. It never reviews, bumps a version, pushes, or opens a PR. A changelog
entry the repo expects with a change is part of the change.

## 1. See what will run

Read the project's own declarations before running anything:

- The project's instruction files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) — a
  declared check or verify command there wins.
- `package.json` scripts, `Makefile`, `justfile`, `Cargo.toml`, `pyproject.toml`,
  CI workflows under `.github/workflows/` — the commands the repo actually runs.

List each check with its source. `CHECKS: none` means the repo declares no
check: there is nothing to run, so say so and stop. **Never invent a command
the repo does not declare.** A command you run yourself is your own result, not
a project check — offer once to declare one with a `verify: <command>` line in
the repo's instruction file.

When a declared command could have side effects you are not sure of, show the
user the listed commands and ask before the first run.

## 2. Loop: run, fix, run

Run each declared check. One line per check: `CHECK <name> <VERDICT> <secs>`.
Only a clean exit is `PASS`/green.

- `FAIL`: treat the failure as an engineering lead — diagnose whether the
  implementation, the check or fixture, an assumption, or missing evidence
  failed, then take the smallest in-scope fix or simplification without
  expanding into unrelated work. A changed source file breaking an untouched
  valid test is your bug, not a pre-existing one; preserve the original
  failure, fix the cause, and verify the result. Call a red "possibly
  pre-existing" only if it was already red on your first run this session,
  before any edit — verify by running the same check on a clean checkout of
  the base in a separate worktree when it matters.
- A test runner that selects no tests for your change ran nothing: fix the
  selector or the test file, or map the gap. A change that selects an absurd
  number of tests (over ~300 files) means the selector is wrong — read the CI
  workflows and run every job they run on a pull request that can run here,
  all shards, not only the tests that belong to the changed files. Fix what is
  red, and name each job that can't run here.
- `ENV` or `TIMEOUT`: a missing tool, service, secret or network. Report it
  with the log line; do not fix the environment or work around it. A `FAIL`
  whose own error says a service, secret or env var is missing is the same:
  report it, do not stub or skip it.
- Rerun one check while fixing it, then a full run after your last edit,
  before you stop.

Never weaken, skip, delete or edit a test, a checker config or a package.json
script to get green. (If a check or fixture itself is proven broken, preserve
the original failure, repair the measurement without lowering its bar, and
rerun.)

Stop on non-progressing churn (failing check/error count stops shrinking, or
the same root cause recurs after testing its premise), on an `ENV`/`TIMEOUT`
blocker, or on an explicit user hold — never on an arbitrary run counter alone.
Never override an explicit user hold. Report what is still red, what was
falsified, and the smallest next step. Before another fix to a stubborn red in
your own change, reproduce it in one focused test and trace its root cause.

## 3. Hand off

Report the exact state: which checks ran, which are green **at this exact
tree**, which are still red and why, and what was falsified along the way.
Only claim green when the checks passed on the current working tree after your
last edit — never from an older commit or a run that executed no tests. Name
anything that could not run here and what is missing.
