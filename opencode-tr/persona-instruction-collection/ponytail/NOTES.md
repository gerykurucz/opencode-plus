# Ponytail for OpenCode — notes

Persona pack: "lazy senior dev" = anti-over-engineering discipline. Despite
the name, it is NOT a quality-cutting persona: it explicitly forbids cutting
validation, error handling, security, accessibility, tests for risky logic,
and anything the user asked for. Token savings come from writing less
unnecessary code, not from doing less work.

## What is in this folder

```
ponytail/
  .opencode/plugins/   index.js, ponytail.mjs, ponytail-frontmatter.cjs  (verbatim from source)
  .opencode/command/   ponytail, ponytail-review, ponytail-audit, ponytail-debt  (verbatim)
  hooks/               ponytail-instructions.js, ponytail-config.js  (plugin dependencies, verbatim)
  skills/              ponytail, ponytail-review, ponytail-audit, ponytail-debt  (verbatim)
```

The plugin is already OpenCode-native (written against the OpenCode plugin
API, both V1 `experimental.chat.system.transform` and V2
`ctx.session.hook`/`ctx.skill.transform`/`ctx.command.transform` paths).
No conversion was needed — only registration.

Dropped from the source set (not token mechanisms; the plugin registers
skills/commands dynamically from these directories, so dropping is safe):
`ponytail-gain` (benchmark scoreboard display), `ponytail-help` (help text),
`ponytail-task-to-pr` (PR workflow). All Claude Code / Cursor / other-platform
machinery (band, statusline, map, runtime, mode-tracker, subagent hook,
`commands/*.toml`, per-platform plugin dirs, i18n, assets, tests) was left
behind.

## How it works (verified in code)

- `ponytail.mjs` appends `getPonytailInstructions(mode)` to the system prompt
  on **every turn** (V1: `experimental.chat.system.transform`; V2:
  `ctx.session.hook('context')` + `('compaction')`).
- `ponytail-instructions.js` reads `skills/ponytail/SKILL.md` and filters it
  to the active level (lite/full/ultra table rows + worked examples only),
  falling back to an identical inline copy if the file is unreadable.
- Mode persists in `~/.config/opencode/.ponytail-active` (written by the
  plugin at runtime; nothing in this collection touches it).
- `/ponytail lite|full|ultra|off` and `/ponytail default <level>` switch and
  persist the level.
- Injection size: ~720 tokens per mode (measured: 2.86–2.93 KB after the
  mode filter drops non-matching table rows/examples). It is a stable
  system-prompt part, so provider prompt caching applies.
- Subagents: the V2 `context` hook applies to sessions the plugin serves; the
  source repo's separate Claude Code `SubagentStart` hook (issue #252) was
  NOT collected — verify subagent coverage in your OpenCode version.

## Registration

Option A — per project (auto-load): copy the `ponytail/` tree's `.opencode/`,
`hooks/`, and `skills/` directories into the project root. OpenCode loads
`.opencode/plugins/index.js` automatically.

Option B — explicit: keep this folder anywhere (internal layout must be
preserved — the plugin uses relative `require('../../hooks/...')` and
`resolve('../../skills')`) and add to `opencode.json`:

```json
{ "plugin": ["<abs-or-relative-path>/ponytail/.opencode/plugins/index.js"] }
```

## Evidence (verified methodology, not just claims)

`benchmarks/results/2026-10-07-agentic.md` in the source repo: 39 tasks × 5
runs × 3 arms (585 headless sessions, Opus 5.5, arms alternate task by task,
fresh temp dirs, CLAUDE.md off, injection proven from transcripts). Results
vs no-skill: −53% LOC, −45% output tokens, −26% cost, −41% time, with hidden
correctness checks 96.7% vs 95.6%, security tier 30/30 passed, risky-logic
test coverage 98% vs 68%, injected-bug catch rate 66% vs 46%. Blind reply
comparison beat the previous persona 110–67. Caveat: measured on Claude Code,
not OpenCode; the mechanism (instruction-following) is harness-agnostic but
re-run your own A/B.

## Quality risks

- Low by design: never-cut list covers validation/security/tests; shortcuts
  must be labeled `shortcut: <limit>, <upgrade path>` and collected by
  `/ponytail-debt` so deferrals can't go permanent.
- The persona adds ~720 tokens/turn of system prompt. For very short
  sessions the injection can exceed what it saves (same caveat caveman
  documents for its voice rules). Long coding sessions are where it pays.
- If your project already has strong AGENTS.md guidance against
  over-engineering, this may be redundant — pick ONE always-on simplicity
  core (ponytail OR caveman lean-core), not both.