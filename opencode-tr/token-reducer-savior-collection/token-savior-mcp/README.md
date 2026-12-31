# token-savior MCP server — OpenCode config pack

Token Savior is an MCP server (stdio) that indexes your repo with
tree-sitter and exposes symbol-level navigation + optional persistent
memory. It converts to OpenCode natively: MCP is an open protocol and
OpenCode reads MCP servers from `opencode.json` — no wrapper needed.

**Verified 2026-12-27**: installed `token-savior-recall==4.24.0` from PyPI
in a clean venv, completed a full MCP handshake (`initialize` →
`tools/list` returned the `optimized` toolset), and made functional calls:
`search_codebase` returned `{"file":"app.py","line_number":2,"content":"def main:","in":"main"}`
and `get_function_source` returned the **full function source** — no
summarization. Missing optional deps (sqlite-vec/fastembed) degrade
gracefully with a stderr note; FTS memory still works.

## Install

```bash
python3 -m venv ~/.local/token-savior-venv        # Python 3.11+ required
~/.local/token-savior-venv/bin/pip install token-savior-recall
# optional, for semantic memory search:
~/.local/token-savior-venv/bin/pip install 'token-savior-recall[memory-vector]'
```

The repo is not needed at runtime — the PyPI package is the distribution.
(Upstream: https://github.com/Mibayy/token-savior, MIT.)

## OpenCode config

Add to `~/.config/opencode/opencode.json` (global) or the project's
`opencode.json`. Config reloads live.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "token-savior": {
      "type": "local",
      "command": ["/home/gery/.local/token-savior-venv/bin/token-savior"],
      "environment": {
        "WORKSPACE_ROOTS": "/absolute/path/to/your/project",
        "TOKEN_SAVIOR_PROFILE": "optimized",
        "TOKEN_SAVIOR_CLIENT": "opencode"
      }
    }
  }
}
```

- `WORKSPACE_ROOTS` is **required**; one absolute path or a
  comma-separated list. Point it at each repo you work on.
- Use the absolute venv binary path, not a bare `token-savior` (OpenCode
  may not inherit your shell PATH).

## Profiles (`TOKEN_SAVIOR_PROFILE`)

The tool manifest itself costs tokens every turn, so profile choice is a
real trade (upstream measurements: `tiny` ~1.5K, `tiny_plus`/`optimized`
~2.5K, `lean` ~7K tokens of manifest):

| Profile | Tools | Notes |
|---|---|---|
| `optimized` | ~15 (Pareto set) | Recommended default. Thin schemas. **Disables memory + capture** (`TS_MEMORY_DISABLE=1`, `TS_CAPTURE_DISABLED=1`) — the benchmark conditions. |
| `auto` | telemetry-sized | Server sizes the manifest from your own usage. |
| `full` | all (~29+) | Everything incl. memory + capture; biggest per-turn manifest cost. |

Start with `optimized`; switch to `full` if you want persistent memory
tools (`memory_save`, `memory_index`, `memory_search`, `memory_get`).

## Caveats

- The server indexes the repo at startup: first call per project is slower;
  `watchfiles` keeps the index fresh afterwards. Long-lived OpenCode
  sessions pay the index cost once.
- Upstream's own re-measured benchmark (tools verified as actually called):
  −59% new tokens, −45% cost, but **+40% wall time** in a fresh-server
  harness. Their headline "97.9% @ −80%" figure comes from a non-public
  harness and is explicitly labeled unverified by the authors.
- The Claude Code hook layer (bash rewriter, memory auto-injection,
  tool-capture hooks) does **not** apply to OpenCode — `ts init` supports
  claude/cursor/gemini/codex/openclaw only. The MCP tools carry the value;
  the hooks are harness-specific (see the collection manifest).
- Pair with the `token-savior-navigation` skill in this collection so the
  agent actually prefers the symbol tools over whole-file reads.

## What makes it quality-preserving (verified in code)

- `get_function_source` returns **full source** at `level=0`; abbreviated
  levels (1+) are opt-in and explicitly labeled
  `[body elided: ... level=0 for source]`.
- Repeat reads of an unchanged symbol return a compact stub **only when the
  stub is shorter than the source** (they measured and fixed a case where
  the stub cost 85 more tokens), the stub says "reuse the body you have,
  never reconstruct it", and any doubt has an escape hatch:
  `force_full=true`. Body-hash invalidation serves full source + diff
  preview the moment the symbol changes.
- Truncation is made visible (`has_more` flags in `truncation.py`) —
  silent truncation is closed by design, with a test that fails if a new
  tool introduces an unflagged bound.