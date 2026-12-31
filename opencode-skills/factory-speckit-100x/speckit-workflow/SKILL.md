---
name: speckit-workflow
description: Spec-driven development workflow from GitHub Spec Kit — constitution, specify, clarify, plan, tasks, implement, analyze — for turning a feature idea into reviewed specs and an executable task list before coding. Use when starting a non-trivial feature, when requirements are fuzzy, or when work must survive context loss.
metadata:
  converted-from: spec-kit-main (templates/ + templates/commands/)
---

# Spec Kit workflow (Spec-Driven Development)

Work from written specs, not from chat memory. Each feature gets a directory under `specs/` (for example `specs/001-user-auth/`) holding its artifacts, so any session — or any agent that lost context — can pick the work up from the files.

This skill is a conversion of GitHub Spec Kit for use without its `specify` CLI: you create the structure and artifacts yourself from the templates.

## Phases

Run the phases in order for each feature. The detailed prompt for each phase lives in `commands/<phase>.md`; the output structure lives in `templates/`.

| Phase | Purpose | Output structure |
|---|---|---|
| constitution | Establish project-wide principles once (stack, quality bars, boundaries) | `templates/constitution-template.md` → `.specify/memory/constitution.md` |
| specify | What and why, for whom — no technology choices; user stories with acceptance criteria | `templates/spec-template.md` → `specs/NNN-feature/spec.md` |
| clarify | Resolve ambiguities in the spec with targeted questions, one at a time, recording answers in the spec | (updates `spec.md`) |
| plan | How: architecture, tech stack, data model, project structure, design decisions — constrained by the constitution | `templates/plan-template.md` → `specs/NNN-feature/plan.md` |
| tasks | Dependency-ordered, independently testable task list derived from the plan; TDD where the plan calls for it | `templates/tasks-template.md` → `specs/NNN-feature/tasks.md` |
| analyze | Non-destructive cross-artifact consistency check: spec ↔ plan ↔ tasks gaps, contradictions, coverage | (report, fix artifacts) |
| checklist | Generate a focused quality checklist for the feature (requirements-quality review aid) | `templates/checklist-template.md` |
| converge | Assess the built codebase against spec/plan/tasks and append remaining unbuilt work as new tasks | (updates `tasks.md`) |
| implement | Execute `tasks.md` sequentially, verifying each task, until done | (code + updated `tasks.md`) |

## How to use the command prompts

`commands/` holds the nine phase prompts ported from Spec Kit's slash commands. They are written for the `specify` CLI harness. When you follow one:

- **Ignore the `scripts:` frontmatter and the `{SCRIPT}` calls.** They resolve template paths and prerequisites through Spec Kit's shell/PowerShell/Python scripts. Do the equivalent directly: create `specs/NNN-feature/` yourself, copy the matching template from `templates/` into it, and fill it in.
- **Ignore the "extension hooks" sections** (`.specify/extensions.yml`) unless the user actually uses Spec Kit extensions.
- **Keep everything else**: the phase's rules, output requirements, gates ("do not proceed until X"), and question etiquette.

## Rules that make it work

- Number features `001`, `002`, … and never reuse a directory.
- `specify` describes *what and why* without stack choices; stack decisions belong to `plan`. If a spec mentions frameworks, move them to the plan.
- `clarify` asks at most a few targeted questions, one at a time, and writes each answer back into the spec. Do not invent answers.
- `plan` must state how the constitution's principles are met; a violation is BLOCKED, not silently waived.
- `tasks` items are small, dependency-ordered and each ends in something verifiable. Mark parallelizable tasks clearly.
- `implement` verifies each task against its acceptance criteria before marking it done; a task that cannot be verified is not done.
- Keep artifacts truthful: when implementation diverges from spec or plan, update the artifact in the same change and say so.
