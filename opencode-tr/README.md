# OpenCode Token-Reduction Collection

Curated, OpenCode-usable items collected by 10 parallel collector agents from the
23 repositories in `../token-reducers/`. Strict selection: only what reduces token
usage **losslessly or quality-preservingly** — nothing that degrades the model's
output (no lossy summarization, no truncation of context the model needs, no
terse-persona rules that skip verification). Mechanism verified in code, not taken
from README claims. Source repos were never modified and never copied wholesale.

**37 skill items · 10 collections · every skill is `<skill-id>/SKILL.md` + supporting
files** (frontmatter `name`/`description` verified, IDs unique tree-wide and vs.
`../opencode-skills/`).

## Collections

| Directory | Items | Source | Highlights |
|---|---|---|---|
| `context-mode-mcp-collection/` | 3 skills + plugin pack | context-mode-main | `ctx_*` skills (ctx-doctor, ctx-stats, ctx-upgrade) + vendored OpenCode-native plugin that sandboxes large tool output behind pointers with retrieval (storage lossless, verified on OpenCode 1.19/2.2) |
| `compression-layers-collection/` | 2 | magic-compact-main, headroom-main | `magic-trim` plugin vendored (reversible history pruning + `read_omitted_content`); Headroom OpenCode integration doc (lossless CCR store, hardening caveats) |
| `context-instructions-collection/` | 2 | claude-token-efficient-main, claude-context-master | `token-efficient-output` on-demand skill (honest math: −2 to −11% output tokens, never an always-on file); `claude-context-mcp` pack (lossless AST-slice retrieval, F1 held / tokens −39% on SWE-bench subset) |
| `graph-research-collection/` | 2 | TokenEconomizer-main, graphify-8 | `tokeneconomizer-opencode` plugin (micro-skills/tool-pruning/loop guard, MIT, verified on 277 SWE-Bench tasks); `graphify-context` skill (tree-sitter graph, exact `file:line` excerpts, `graphify install --platform opencode`) |
| `persona-instruction-collection/` | 15 | caveman-main, ponytail-main | ponytail persona system (benchmark-backed: quality *improved* while code shrank 53%), lean-core, 6 caveman task-skills, caveman-compress (per-turn memory-file compression), explore-fastcontext, cavecrew subagents |
| `rendering-rust-engines/` | 1 | rtk-develop | `rtk-opencode` OpenCode plugin (Apache-2.0 parts only; dedup/ansi/progress filters with fail-open guards + byte-faithful recall). **pxpipe excluded** — image-rendered code is lossy for coding (0/15 verbatim hex recall on Opus, silent glyph confabulations) |
| `token-optimizer-collection/` | 1 skill + plugin | token-optimizer-main | `context-hygiene` skill (lossless habits: no rereads, ranged reads, diagnose-before-rerun); native OpenCode plugin PolyForm-NC (license-restricted, documented as reference) |
| `token-reducer-savior-collection/` | 3 | token-savior-main | `token-savior-mcp` pack (live-verified: full unsummarized function source), `token-savior-navigation` skill (symbol-scoped reads, `force_full` escape), `log-dedup` skill (order-preserving output collapsing) |
| `tooling-usage-collection/` | 0 | free-claude-code-main, Claude-Code-Usage-Monitor-main, claude-usage-main | Excluded whole-repo: model substitution via proxy, observational monitors only — no lossless token-saving mechanism |
| `browser-review-collection/` | 8 | code-review-graph-staging | 7 skills (build-graph, explore-codebase, review-changes, review-delta, review-pr, debug-issue, refactor-safely) + `code-review-graph-mcp` wrapper; tree-sitter graph, exact context, 63x fewer tokens vs full codebase reads. **agent-browser excluded** — a11y-tree snapshots lossy for coding, duplicates OpenCode's built-in browser |

## Each collection has `.manifest.md`

Dot-prefixed (skipped by OpenCode discovery) and lists every item: source path →
purpose → token-saving mechanism (verified in code?) → lossless verdict →
converted?, plus Convertable-skipped and Excluded sections with mechanism-based
reasons.

## Convertable notes

Items great for token reduction but not OpenCode-native were converted in place:
OpenCode plugin files vendored, skill packs copied verbatim where already in
OpenCode format (`SKILL.md` with `name`/`description` frontmatter), MCP servers
documented as `opencode.json` `mcp` config snippets, harness-specific machinery
stripped, relative paths kept. Items that cannot be converted without losing value
are documented as Convertable-skipped or Excluded with reasons.

## What was deliberately excluded (quality filter)

- **pxpipe** (image-rendered context): lossy for code — models confabulate glyphs silently; not greppable/diffable
- **agent-browser**: a11y-tree snapshots lose layout/dynamic content; OpenCode has a built-in browser
- **free-claude-code**: model substitution via proxy (changes which model answers — quality changes, not token reduction)
- **Claude-Code-Usage-Monitor / claude-usage**: observational dashboards only — save no tokens
- **token-reducer-main / token-reducer-master**: their "90%+" compression is lossy in code (signatures only, docstrings cut, variable renaming); one "fail_safe" module is empty vaporware
- **leanctx**: its one lossless strategy (dedup) skips tool-linked messages in code; compressors are lossy per their own benchmark
- **token-optimizer-mcp**: every compression path is lossy, Anthropic-locked, or build-locked; zero collectable files
- TokenEconomizer tool pruning: not yet wired for OpenCode ("opencode | nothing yet"); micro-skills + loop guard work

## Wiring into OpenCode

Each skill installs per its own `install.md` (usually `skill install --platform opencode`
or copying into `~/.config/opencode/skills/` / `.opencode/skills/`). Items that are
OpenCode *plugins* (context-mode, tokeneconomizer, rtk) go into
`~/.config/opencode/plugins/` and are listed in the `plugin` array of
`~/.config/opencode/opencode.json`. Config reloads live; `/reload` forces it.

Token note: always-on skills cost input tokens every turn. Prefer on-demand skills
(`@skill-id`) for anything you don't need on every turn; see each manifest's
honesty notes for per-turn estimates (e.g. ponytail ~720 tok/turn, lean-core ~560
tok/turn — pick one always-on core, not both).