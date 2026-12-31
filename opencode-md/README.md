# opencode-md — universal AI-acceleration markdown templates

Templates for coding projects: a master `AGENTS.md` (build/test/lint
commands, code workflow, version-control/review rules, safety, definition of done), thin
`CLAUDE.md`/`GEMINI.md` wrappers that import it, a standalone Copilot
instructions file, and planning files (`ROADMAP.md`, `SPEC.md`,
`TASKS.md`, `TODO.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md`) for tracking
code work from direction → spec → tasks. Copy into a repo, fill the
`<PLACEHOLDERS>`, run every command once to verify it.

## Quickstart (5 minutes)

1. Copy **`AGENTS.md`** to your project root. This is the single source of
   truth — OpenCode and other AGENTS.md-aware tools read it natively.
2. Fill every `<PLACEHOLDER>` (search the file for `<`), delete sections
   that don't apply. Verify commands by actually running them once.
3. Add wrappers for the other tools you use:
   - **`CLAUDE.md`** → project root (Claude Code imports `@AGENTS.md`).
   - **`GEMINI.md`** → project root (Gemini CLI imports `@AGENTS.md`).
   - **`copilot-instructions.md`** → `.github/muse-instructions.md`
     (standalone condensed copy — Copilot can't import; keep it synced
     with AGENTS.md).
4. Add planning files when the work grows: `ROADMAP.md` (direction),
   `SPEC.md` + `TASKS.md` (per feature), `TODO.md` (scratchpad),
   `ARCHITECTURE.md` (system map), `CONTRIBUTING.md` (setup/review workflow).

## File map

| File | Goes to | Role |
|---|---|---|
| `AGENTS.md` | repo root | **Master.** Commands, workflow, conventions, safety, definition of done. The substantive instruction file. |
| `CLAUDE.md` | repo root | Thin wrapper: `@AGENTS.md` import + Claude-only deltas. Never duplicate rules here. |
| `GEMINI.md` | repo root | Thin wrapper: `@AGENTS.md` import + Gemini-only deltas. |
| `copilot-instructions.md` | `.github/muse-instructions.md` | Standalone condensed core for GitHub Copilot (no import support). Sync manually. |
| `ROADMAP.md` | repo root | Vision, principles, horizons (Now/Next/Later), milestones, progress log. |
| `SPEC.md` | repo root or `specs/<feature>/` | Feature contract: problem, goals/non-goals, normative requirements, acceptance criteria. |
| `TASKS.md` | next to its SPEC | Execution checklist: ordered tasks, each with files + verification. |
| `TODO.md` | repo root | Rolling scratchpad (Now/Next/Later). Graduates to SPEC+TASKS when scoped. |
| `ARCHITECTURE.md` | repo root | System map: principles, components, data flow, decisions/invariants. |
| `CONTRIBUTING.md` | repo root | Dev workflow: setup, PR checklist, commit conventions, reporting. |

## Design principles

1. **Single source of truth.** Rules live in `AGENTS.md`; `CLAUDE.md` /
   `GEMINI.md` wrappers only import it (`@AGENTS.md`). Copilot is the one
   exception (no imports) — condensed standalone copy, synced by hand.
2. **Lean core, linked depth.** `AGENTS.md` carries commands + behavior +
   safety; deep detail links out (`ARCHITECTURE.md`, docs). Bloated
   instruction files tax every session's context — brevity is a feature.
3. **Exact commands beat prose.** Command tables must contain real,
   runnable commands — verify each one before committing the template.
4. **Behavioral core.** Think-before-coding, simplicity-first, surgical
   changes, goal-driven verification (§3 of `AGENTS.md`).
5. **Proportionality.** A typo fix needs no SPEC; a feature needs
   SPEC → TASKS with acceptance criteria. Validation scales with change
   size, but "done" always requires evidence.
6. **Link, don't copy — and update the owner.** Behavior changes update
   the doc that owns that behavior; stale copies are how instructions rot.

## Customization checklist

- [ ] All `<PLACEHOLDERS>` replaced (search for `<`)
- [ ] Every command in §2 actually run once and pasted verbatim
- [ ] Stack rows in §1 match reality (non-applicable rows deleted; versions pinned where repo pins them)
- [ ] Project-specific conventions in §4 filled; generic examples deleted
- [ ] Ask-before list (§6) tailored to your risk profile
- [ ] Wrappers copied only for tools configured for this repo
- [ ] Planning files deleted until needed (empty templates help nobody)
- [ ] Nested `AGENTS.md` added for monorepo subsystems with distinct rules

## Maintenance

- Instruction files are code: change them like code, review diffs before merging.
- Refresh commands/conventions when the stack changes (same change).
- Prune `TODO.md`/`TASKS.md` done items regularly; move shipped roadmap
  items to the changelog if the repo keeps one.

## Compatibility

| Tool | Reads | Template |
|---|---|---|
| OpenCode | `AGENTS.md` (native) | `AGENTS.md` |
| Claude Code | `CLAUDE.md` (`@import` expands) | `CLAUDE.md` wrapper |
| Gemini CLI | `GEMINI.md` (`@path` context inclusion) | `GEMINI.md` wrapper |
| GitHub Copilot | `.github/muse-instructions.md` | `copilot-instructions.md` |
| Other AGENTS.md tools (Codex, Cursor, …) | `AGENTS.md` | `AGENTS.md` |

If an environment doesn't expand `@AGENTS.md`, the fallback sentence in
each wrapper ("read AGENTS.md first") still routes the agent correctly.
