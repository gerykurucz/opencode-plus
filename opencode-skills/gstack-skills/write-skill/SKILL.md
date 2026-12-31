---
name: write-skill
description: "Write or slim an agent skill without bloat: edit ladder, levels, drift and size checks, full diets. Use when writing, reviewing or improving a SKILL.md."
---
<!-- Adapted for OpenCode from gstack's /write-skill skill (garrytan/gstack, MIT); gstack tooling references replaced with plain size/size checks. -->

# Write-skill: write and improve skills, lean

## 1. Find the skill

Locate the skill's `SKILL.md` and measure it: `wc -c SKILL.md` plus every file
it loads (`references/`, `sections/`). Know what kind of file it is before
editing:

- **User-owned skill**: edit it in place.
- **Generated skill** (a header says it is generated from a template): never
  edit the generated file; edit the template or generator, then regenerate.
  After a merge conflict in a generated file, fix the template and generate
  again; never pick a side.

## 2. Levels

Put each fact on the lowest level that still reaches the agent before it needs it.

| Level | Holds | Loaded |
|---|---|---|
| description | one trigger per case | every session |
| SKILL.md | what every task needs | every use |
| `references/` | what some tasks need, behind a line saying when to read it | that case |
| the tool's `--help` | flags, values, examples | when the agent picks the command |
| the tool's replies, errors, tests | the right name, the fix, the next step | when a guess is wrong |

## 3. Edit ladder

Stop at the first step that handles the change.
1. **Fix it below the skill.** A clearer error, a flag, a check or a test in the tool. Prose is for judgment calls.
2. **Earn its place.** Add a skill, step, instruction, check or default only with evidence it helps frontier models, or a dated plan to measure it. If a fresh session does it right without the line, add nothing.
3. **Edit, don't append.** Change the line that already covers the idea; each meaning lives in one place.
4. **Pick its level** (section 2).
5. **Rule, not story.** One positive rule under a short name; the incident goes in the commit message.

Keep two or three safety lines inline for each risky area: writes, data leaving the machine, paid spend.
When code changes a name or flag a skill teaches, update the skill in the same change.

## 4. Check and record

- Measure the skill before and after (`wc -c` on every file it loads), and put
  `Skill-Size: <before>→<after> bytes (<file>)` in the commit message. Growing
  over 10% since its last diet commit means diet it instead of adding.
- Record evidence in the commit message: `Evidence: <run id, results file or
  commit>`, `Evidence: plan <tasks file or prereg> measure_by <date>` or
  `Evidence: safety: <reason>`.
- Run the skill's own tests or parity checks if the repo has them; a red
  context-budget check means diet, not a higher ceiling.
- Rerun the case that prompted the change in a fresh session.

## Look up the rest

- Full diet of a large, bloated or drifted skill → read `references/diet.md` in this skill's directory.
