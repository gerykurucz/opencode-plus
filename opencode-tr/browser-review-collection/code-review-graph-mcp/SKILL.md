---
name: code-review-graph-mcp
description: Wrapper skill for the code-review-graph MCP server and CLI: tree-sitter code knowledge graph that serves small, exact context (affected files, blast radius, risk scores) so the assistant reads only what a change touches — measured 63x fewer tokens than reading whole codebases (fastapi 357x). Lossless: graph edges come from tree-sitter AST and context is exact file content, not summaries. Register via `code-review-graph install --platform opencode`. MIT license.
---

# code-review-graph-mcp — review-focused graph context

Source: `token-reducers/code-review-graph-staging/` (MIT). The seven skills under `build-graph/`, `debug-issue/`, `explore-codebase/`, `refactor-safely/`, `review-changes/`, `review-delta/`, `review-pr/` are copied verbatim (they are already OpenCode-format `SKILL.md` files).

## Why it passes the strict filter

- **Exact, not summarized**: the assistant asks the graph for the smallest set of files a change can reach (blast radius via callers/dependents/tests, risk-scored) and reads only those files. Content returned is exact file content from tree-sitter-parsed code — never an LLM summary of it.
- **Token saving verified**: benchmark across 6 repos shows ~63x fewer tokens per question than reading the whole codebase (median; 35x–358x, fastapi 358x); 6.65x vs an agent that greps and reads the top 3 files.
- **Incremental and local**: one SQLite file per repo, nothing leaves your machine, updates re-parse only changed files (~2.5s for a two-file edit in django).

## What is NOT collected

- `tests/`, `diagrams/`, `docs/`, GitHub Action, VS Code extension, eval data — not needed to use the MCP/CLI.
- Cloud embeddings are opt-in; local graph uses no embeddings at all.

## Registration (OpenCode)

```
# Install the CLI
uv tool install code-review-graph      # or pipx/pip

# Build the graph for the current repo
code-review-graph build

# Register OpenCode (MCP entry + hooks + skill files)
code-review-graph install --platform opencode   # or --project for one repo

# Incremental updates as you work
code-review-graph update
```

Then review with graph context:

```
Review my changes                          # assistant uses MCP tools
code-review-graph detect-changes --brief   # what my last change touches
```

Skills bundled: `build-graph`, `debug-issue`, `explore-codebase`, `refactor-safely`, `review-changes`, `review-delta`, `review-pr` (load via `@skill-id`).

## Honesty notes (from upstream)

- Impact "recall 1.0" is circular — ground truth comes from the same graph edges the predictor walks (an upper bound).
- Tiny single-file edits can cost more via the graph than reading the file.
- Impact analysis flags files that *might* be affected → false positives on large graphs; the graph narrows scope, doesn't replace reading implementation + tests before changing code.
