---
name: graphify-context
description: Lossless codebase context via a local knowledge graph: exact tree-sitter AST extracts (file:line anchors, verbatim code excerpts, no summarization) queried with `graphify def/callers/callees/chain/importers/tests/outline` (tens of tokens each) or `graphify query/path/explain` for broad questions. Build once per repo with `graphify .`, keep updated with `graphify . --update`, register with `graphify install --platform opencode`. Code extraction needs no API key and nothing leaves your machine. Apache-2.0.
---

# graphify-context — graph-powered codebase context

Source: `token-reducers/graphify-8/` (Apache-2.0). Converted from the upstream `skills/graphify/SKILL.md`; reference pages bundled under `references/`.

## Why it passes the strict filter

- **Lossless retrieval**: code is parsed with tree-sitter AST (deterministic, local, no LLM). Query results are exact code excerpts with `file:line` anchors — not summaries, not embeddings, nothing inferred-into-fact. Edges carry `EXTRACTED`/`INFERRED` confidence tags so you can tell source from resolution.
- **Token saving without loss**: instead of grepping and reading whole files, run terse lookups that print a few `file:line` lines, then read only the pointed-to lines:
  - `graphify def NAME` — where a symbol is defined
  - `graphify callers NAME [--depth N]` / `callees NAME` — call sites in/out
  - `graphify chain FROM TO` — shortest directed call path
  - `graphify importers FILE_OR_MODULE` — files importing a module
  - `graphify tests NAME` — tests exercising a symbol
  - `graphify outline FILE` — a file's symbols with line numbers (instead of reading the whole file)
  - `graphify query "<question>"` — scoped subgraph for broad questions (budget/depth caps keep it small)
- Read-only graph queries never modify code; the graph is a sidecar (`graphify-out/`) next to your repo.

## What is NOT collected

- The `graphifyy` PyPI package itself, docs site, benchmarks, evals, Docker/MCP tooling, semantic-extras (pdf/office/video/neo4j/…) — install the CLI per install.md and add extras only if you need them.
- Semantic extraction of docs/papers/images needs an LLM backend (Gemini by default if a key is set; otherwise the host session). Code-only corpora skip it entirely.

## Registration (OpenCode)

```
# Install the CLI (uv tool recommended; pipx/pip also work)
uv tool install graphifyy

# Build the graph for the current repo (code-only, free, offline)
graphify . --no-viz

# Keep it current as you work
graphify . --update

# Register the skill into OpenCode
graphify install --platform opencode   # or --project for one repo
```

Then query the graph instead of re-reading files:

```
/graphify-context def AuthMiddleware
/graphify-context callers DatabasePool --depth 2
/graphify-context query "how does auth connect to the database?"
```

The skill works whether or not a graph exists yet — without one, prefer `grep`/`Read` for a single lookup and build the graph when you expect many questions against the corpus.

## Honesty notes (from upstream)

- Batch labeling is capped per call (~16k tokens); failed batches keep hub-derived names — labels may be generic.
- Query recall@10 = 0.497 on LOCOMO; QA accuracy 45.3% — the graph narrows scope, it does not replace reading the implementation and its tests before changing code.
- Small single-file edits can cost more tokens via the graph than reading the file.
