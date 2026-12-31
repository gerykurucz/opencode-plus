---
name: token-savior-navigation
description: Prefer token-savior MCP structural navigation tools (search_codebase, get_function_source, read_lines, find_symbol, dependency graph, replace_symbol_source) over whole-file Read/Grep when those MCP tools are available. Use when locating code in a repository, reading a function or class, tracing callers/callees, or editing a symbol by name. Only relevant if the token-savior MCP server is configured in opencode.json.
---

# token-savior navigation

Token-savior indexes the repo with tree-sitter and exposes symbol-level
tools. Savings come from navigation discipline: one symbol-scoped call
instead of reading whole files, and full source on demand instead of
summaries. Nothing is summarized away — abbreviated views are opt-in and
labeled.

## Tool map (verified against tool_schemas.py / code_nav.py)

| Need | Tool | Why it beats the native path |
|---|---|---|
| Find code | `search_codebase` (pattern, max_results, semantic?) | Replaces Grep/rg; each hit names the enclosing function/class (`in`), so "where is X used" is one call. `semantic=true` ranks by meaning. |
| Find by regex with context | `search_in_symbols` | Adds enclosing function/class per match. |
| Read a function/class | `get_function_source` / `get_class_source` (name, force_full?, level?) | Full source of the symbol, no path needed — no whole-file read. Batch up to 10 via `names`. |
| Read an exact range | `read_lines` (file_path + line span) | Precise slices instead of full files. |
| Locate a symbol | `find_symbol` | Definition site without searching. |
| Structure of a file | `get_structure_summary`, `get_functions`, `get_imports` | Outline instead of raw source. |
| Who calls what | `get_dependencies`, `get_dependents`, `get_file_dependents` | Graph queries instead of grep archaeology. |
| Edit a whole symbol | `replace_symbol_source`, `insert_near_symbol`, `edit_lines_in_symbol`, `add_field_to_model` | Rewrite by symbol name, no Read needed. |
| Repo state | `get_git_status`, `get_changed_symbols` | Structured status; changed symbols only. |

## Discipline

1. Locate with `search_codebase` / `find_symbol`; then pull the exact
   symbol with `get_function_source` or the exact range with `read_lines`.
   Do not read whole files to find one function.
2. `level=0` returns full source. Levels 1+ abbreviate and are labeled
   `[body elided: L{level} abbreviation; level=0 for source]` — if you see
   that label and need the body, re-call with `level=0`.
3. **CSC cache**: re-reading a symbol whose body has not changed returns a
   compact stub ("body unchanged since last view") instead of the source.
   If you do not actually have the body (fresh context, parallel subagent,
   after compaction), re-call with `force_full=true`. Never reconstruct a
   body you have not seen.
4. Truncated results are flagged (`has_more` / bounds). If flagged, narrow
   the query or raise `max_results` — do not assume you saw everything.
5. If memory tools are present (`memory_index`, `memory_search`,
   `memory_get`), use progressive disclosure: `memory_index` first (~15
   tokens/result), escalate to `memory_search` (~60) only on a match, then
   `memory_get` (~200) for full content. Do not bulk-fetch memory.

## Caveats

- The server indexes at startup; first call per project is slower, then
  watchfiles keeps it fresh.
- Tool manifest itself costs tokens per turn. The `optimized` profile
  (~15 tools) is the recommended trade; see the token-savior-mcp README.
- Memory and capture tools are disabled under `TOKEN_SAVIOR_PROFILE=optimized`;
  use `full` or `auto` if you want persistent memory.