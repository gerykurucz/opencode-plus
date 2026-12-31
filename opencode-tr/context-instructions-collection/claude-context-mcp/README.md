# claude-context MCP — OpenCode integration note

Source: `token-reducers/claude-context-master` (zilliztech/claude-context,
MIT, v0.1.16). The 28M monorepo is NOT copied — the MCP server ships as the
npm package `@zilliz/claude-context-mcp`, so OpenCode only needs the config
snippet in `opencode-mcp-snippet.json`.

## What it is

An MCP server adding semantic code search over an indexed codebase. Tools:
`index_codebase`, `search_code`, `clear_index`, `get_indexing_status`
(verified in `packages/mcp/src/index.ts`).

## Token-saving mechanism — verified in code, and it is lossless

- Code is split into chunks and stored as VERBATIM source text:
  `packages/core/src/splitter/ast-splitter.ts` line 80:
  `content: code.slice(start, range.end)` (AST splitter with fallback).
  Storage comment at `context.ts:1018`: "Full text content for BM25 and
  storage". No summarization anywhere in the pipeline.
- `semanticSearch` (`packages/core/src/context.ts:531-640`) returns
  `content: result.document.content` plus `relativePath`, `startLine`,
  `endLine`, `language`, `score` — exact chunks with line anchors, so the
  agent can jump to and read the full file when needed.
- Hybrid search (dense + BM25 sparse, RRF rerank) is opt-in via
  `HYBRID_MODE=true`.

Why it saves tokens: the agent retrieves a few relevant chunks instead of
grep-and-read sweeps across many files. Retrieval quality is measured, not
assumed (below). Residual risk: semantic search can miss code that grep
would find — mitigated by F1 parity in their eval and by the agent keeping
grep/read as fallback tools.

## Evaluation (source repo, `evaluation/README.md`)

SWE-bench Verified subset (30 instances, 2-file fixes), GPT-4o-mini,
LangGraph ReAct agent, 3 runs per arm, baseline = grep/read-only agent:

| Metric | Baseline | + claude-context | Delta |
|---|---|---|---|
| Retrieval F1 | 0.40 | 0.40 | comparable |
| Avg tokens | 73,373 | 44,449 | -39.4% |
| Avg tool calls | 8.3 | 5.3 | -36.3% |

This is a two-sided eval (quality metric held, not just tokens) — the
standard the terse-instruction repo only partially meets.

## Requirements / costs

- Embedding provider (pick one): OpenAI, VoyageAI, Gemini, or Ollama LOCAL
  (`OLLAMA_MODEL`/`OLLAMA_HOST`, e.g. nomic-embed-text) — local embeddings
  avoid per-index API fees.
- Vector DB: Zilliz Cloud (managed Milvus, free tier) or self-hosted
  Milvus via Docker. This is the real operational cost — heavier than a
  rules file; only worth it on large codebases with repeated sessions.
- Indexing cost is one-time embedding API spend, NOT agent context tokens.
- Env var details: source repo `docs/getting-started/environment-variables.md`
  and `.env.example`.

## Usage in OpenCode

1. Merge `opencode-mcp-snippet.json` into opencode.json (config reloads live).
2. First session per repo: call `index_codebase` with the absolute path.
3. Then use `search_code` for localization; read full files via the returned
   line anchors when exact context matters.

## Registration suggestion

Add as an MCP server, not a skill (it is a tool, not instructions). Name the
entry `claude-context`. If the boss wants zero-infrastructure token savings
only, this item is optional — the skill in ../skills/ stands alone.
