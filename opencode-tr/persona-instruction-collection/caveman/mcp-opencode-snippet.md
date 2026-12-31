# Caveman MCP — OpenCode config snippet

Adds the Caveman Engine compression tools to OpenCode as a local MCP server.
Source: `token-reducers/caveman-main/mcp/` (Go engine + MCP server, Apache-2.0).

## Config

Merge into `~/.config/opencode/opencode.json` (global) or project `opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "caveman": {
      "type": "local",
      "command": ["npx", "-y", "caveman-mcp"],
      "enabled": true
    }
  }
}
```

To use a binary you have reviewed instead of the npm-downloaded one:

```json
{
  "mcp": {
    "caveman": {
      "type": "local",
      "command": ["npx", "-y", "caveman-mcp"],
      "environment": { "CAVEMAN_MCP_BIN": "/path/to/reviewed/caveman-mcp" },
      "enabled": true
    }
  }
}
```

## Tools exposed (verified in `mcp/server.go` + `mcp/README.md`)

| Tool | Purpose |
|---|---|
| `caveman_compress` | Compress a string (logs, JSON, test output, code listings); returns compressed text + `recovery_handle` (null on pass-through) |
| `caveman_retrieve` | Byte-exact original by handle; optional `query` ranks records |
| `caveman_stats` | Per-process compression totals (tokens before/after, ratio, `basis:"inferred"`) |
| `caveman_toon_encode` / `caveman_toon_decode` | Explicit JSON↔TOON |

## Honest caveats (read before enabling)

1. **First run downloads a binary.** The npm launcher fetches a key-signed Go
   binary into `~/.caveman/bin` (checksum manifest + SHA-256 verification).
   That is a network + trust decision; set `CAVEMAN_MCP_BIN` if you want to
   review the binary first.
2. **Compression is lossy but reversible.** Every drop is recoverable via
   `caveman_retrieve`; incompressible/malformed input passes through unchanged
   (`ratio:0`, never an error); unknown modes fail closed to pass-through.
   The engine stores original bytes locally (≤512 MiB default cap) before
   emitting a lossy result.
3. **The headline savings are NOT from this path.** The "42.9% cheaper
   sessions" number comes from Caveman's *proxy* integration, which shrinks
   tool outputs automatically between agent and model. Over MCP, the model
   must opt in per call (compress a big output it is about to reason over).
   Expect materially less savings than the proxy number here.
4. **Runtime unverified in this collection pass.** Mechanism verified by code
   reading (`engine/README.md`, `mcp/server.go`, fail-closed tests present);
   no binary was executed here.
5. Local-only at runtime (opens no network connection) and inference-only
   (never claims `verified` savings) per the MCP README.