# Roadmap: <PROJECT_NAME>

<!-- Universal template · opencode-plus/opencode-md
     A roadmap is outcomes + horizons, not a task list. Link items to
     issues/milestones/SPECs instead of duplicating detail here; when work
     ships, move detail to the changelog/release notes if the repo keeps
     them, and keep only the signal here.
     Keep dates honest: use horizons unless a date is committed. -->

<One or two sentences: capabilities this codebase will gain, and the technical reason.>

## Vision

<Long-term target capabilities: what the code will be able to do that it cannot do today.>

## Guiding principles

- **<Principle>** — <what it means in practice for prioritization choices>.
- **<Principle>** — <…>
- **<Principle>** — <…>

## How this roadmap works

- **Now** — committed work in flight (owned, spec'd). Items here have owners.
- **Next** — agreed direction, breakdown pending. Items here need a SPEC.
- **Later** — exploring; no commitment yet. Items here need validation first.
- **Not planned** — explicitly out of scope (see below), so nobody has to guess.

Living detail (issues, milestones, boards) is tracked in <link to this
repo's issue tracker / milestone / board>. This file is the durable summary —
if links rot or priorities move, update this file, then the tracker.

Treat targets as estimates: when a milestone's SPEC shows different scope,
update the target here and log it under Progress log.

## Milestones

| ID | Milestone (outcome, not task) | Target | Status | Spec / tracking |
|---|---|---|---|---|
| M1 | <outcome delivered in code> | <target horizon/date> | <planned · in progress · shipped> | <SPEC.md / issue / PR link> |
| M2 | <…> | <target> | planned |  |

Status key: `planned` (in Next) · `in progress` (in Now, has owner + SPEC) ·
`shipped` (evidence linked; detail moves to changelog if the repo keeps one).

## Now

<!-- Current horizon only. Every item: owner + SPEC/issue link + outcome. -->

- **<Milestone/theme>** (<owner>) — <outcome in one line>. Spec: <link>.
- <item, one line, linked>

## Next

- <theme/outcome> — needs SPEC + owner before it can move to Now.
- <item>

## Later / exploring

- <idea worth validating, with the question it must answer first>
- <item>

## Not planned / out of scope

Explicitly out, with the reason — this section prevents recurring debate.

- <thing> — <why not: e.g. conflicts with <principle>; belongs in a separate plugin/project>.
- <thing> — <why not>.

## Proposing roadmap changes

- Propose changes via <this repo's proposal channel, e.g. an issue or RFC>,
  describing the problem and the outcome, not just a solution.
- Roadmap-aligned contributions get priority review.
- Bugs: file with reproduction steps; security issues: <private reporting
  link — never file publicly>.

## Progress log

<!-- Append-only. One line per shipped milestone or priority shift. -->

| Date | Milestone / change | Evidence |
|---|---|---|
| <YYYY-MM-DD> | <shipped or reprioritized> | <release / PR / issue link> |

## Revision history

| Date | Change | By |
|---|---|---|
| <YYYY-MM-DD> | Roadmap v1 created | <name/team> |
