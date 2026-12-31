---
name: agentmemory-setup
description: Install and configure AgentMemory persistent memory for OpenCode - local server, MCP connection, auto-capture plugin, and /recall /remember commands. Use when setting up cross-session memory for coding agents, or when agentmemory MCP tools are missing or misconfigured.
---

# AgentMemory Setup for OpenCode

AgentMemory gives OpenCode agents persistent, local-first memory: save a decision in one
session and recall it in the next. The server runs locally (no cloud, no external DB).
This skill installs the three pieces: the server, the MCP connection, and the OpenCode
capture plugin bundled beside this file.

Companion skills (only useful once the server is running): `memory-discipline`,
`remember`, `recall`, `forget`, `lesson`, `commit-context`, `agentmemory-mcp-tools`,
`agentmemory-config`.

## Prerequisites

- Node.js >= 20 with npm and npx (`node -v`).
- macOS/Linux automatic engine install also needs `curl`, POSIX `sh`, `tar`.
- Default ports 3111 (REST/MCP), 3113 (viewer), 49134 (engine) must be free.

## 1. Start the server

```bash
npx -y @agentmemory/agentmemory@latest status   # check first
npx -y @agentmemory/agentmemory@latest          # start (dedicated terminal)
```

Server listens on `http://localhost:3111`. Default keyless mode needs no API key and
disables vector embeddings; `memory_recall` / `memory_smart_search` then use BM25.
Semantic recall is opt-in (`EMBEDDING_PROVIDER=local` for on-device embeddings, first
use downloads a model). Persistent state defaults to `$XDG_DATA_HOME/agentmemory`
(Linux) or `~/Library/Application Support/agentmemory` (macOS); override with
`--data-dir <path>` / `AGENTMEMORY_DATA_DIR` and reuse the override on every restart.
For unattended runs set `CI=1`. Re-run onboarding anytime with
`npx -y @agentmemory/agentmemory@latest --reset`.

## 2. Configure the MCP server

Add to `~/.config/opencode/opencode.json` (or the project's `.opencode/opencode.json`):

```json
{
  "mcp": {
    "agentmemory": {
      "type": "local",
      "command": ["npx", "-y", "@agentmemory/mcp"],
      "enabled": true
    }
  }
}
```

## 3. Install the capture plugin

The file `agentmemory-capture.ts` sits beside this SKILL.md. OpenCode auto-loads every
plugin file in `~/.config/opencode/plugins/`:

```bash
mkdir -p ~/.config/opencode/plugins
cp <this-skill-dir>/agentmemory-capture.ts ~/.config/opencode/plugins/
```

Warning: do NOT also list it under `"plugins"` in `opencode.json` - that registers the
same plugin twice and every event gets captured twice (doubled observations). If that
happens, remove the `"plugins"` entry and keep the file in the auto-load directory.
Alternatively keep the file elsewhere and point the config key at it:

```json
{ "plugins": ["./my-plugins/agentmemory-capture.ts"] }
```

Only one of the two locations may be in effect.

OpenCode 1.x uses the V1 key instead: `{ "plugin": ["./my-plugins/agentmemory-capture.ts"] }`.
The single plugin file supports both OpenCode 1.x and 2.x plugin APIs (default export
carries `id` + `setup(ctx)` for 2.x and `server` hooks for 1.x); it was validated
against OpenCode v2.0.22/v2.0.24 and 1.17.10/1.18.34.

## 4. Add the slash commands

Copy the bundled commands into the global (or project) `.opencode/commands/` directory:

```bash
mkdir -p ~/.config/opencode/commands
cp <this-skill-dir>/commands/recall.md ~/.config/opencode/commands/
cp <this-skill-dir>/commands/remember.md ~/.config/opencode/commands/
```

`/recall [query]` wraps `memory_smart_search` + `memory_lesson_recall`;
`/remember [text]` wraps `memory_save`.

## 5. Verify

Restart OpenCode or open a new session. The plugin auto-captures reads, shell calls,
and session events. Check `npx -y @agentmemory/agentmemory@latest status` and try
`/remember test` followed by `/recall test`.

## Troubleshooting

- Memory tools missing from the agent: MCP not configured (step 2) or server not running.
- Doubled observations: plugin registered twice (step 3 warning).
- Full diagnostics, env vars, ports, and feature flags: see the `agentmemory-config` skill.
- Upstream runbook and docs: https://github.com/rohitg00/agentmemory (INSTALL_FOR_AGENTS.md, docs/).
