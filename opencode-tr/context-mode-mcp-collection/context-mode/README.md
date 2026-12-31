# context-mode — OpenCode-native context window saver (vendored)

Vendored from `token-reducers/context-mode-main` (upstream: github.com/mksglu/context-mode,
npm package `context-mode` v2.2.25, license Elastic-2.0). This folder is the OpenCode-relevant
subset of the npm package, verified byte-for-byte against the upstream `SHA256SUMS`
(the three `skills/` files match the upstream `pi/skills/` entries — they use the generic
`ctx_*` tool names OpenCode lists, not the Claude Code MCP-prefixed names).

## What it does (mechanism verified in code, not README claims)

An in-process OpenCode plugin (no external server) that keeps large tool output out of the
model's context window:

1. **Sandboxed execution** (`ctx_execute`, `ctx_batch`): runs shell/JS/TS/Python commands in a
   sandbox, indexes the FULL output into a local SQLite (node:sqlite, FTS5) database under
   `~/.context-mode`, and returns only the best-matching part plus a search pointer.
2. **Replace on post-tool** (`execute.after` hook): any tool output over 4096 bytes is stored
   whole in the database; the model receives a short pointer line
   (`Cut, N B. Call ctx_search({queries:[...], source:...})`) instead of the raw output.
3. **Read/shell redirect** (`execute.before` hook): large `read`/`bash` calls and raw
   `curl`/`wget`/inline-HTTP/build commands are denied at the hook with a reason naming
   `ctx_execute` — the full content stays on disk/indexed, nothing is dropped.
4. **Index + search** (`ctx_index`, `ctx_search`): files and URLs are indexed in chunks;
   FTS5 (BM25 + MMR) search returns matching snippets/lines. Whole lines only — the search
   code never cuts a line mid-content.
5. **Session continuity** (`ctx_resume`, compaction hook): after a host compaction, a
   <=2 KB state block of scored journal rows is pushed; rows over 640 bytes become
   `ctx_resume(seq:N)` pointers — full rows remain retrievable from the journal.

**Lossless verdict:** storage is lossless — nothing is deleted; access becomes
retrieval-based (search/pointer). Quality-preserving with one caveat: the model sees a
preview + pointer instead of raw output beyond 4 KB, and must call `ctx_search` /
offset-reads to see the rest. The code mitigates this with a 4 KB best-match inline preview,
explicit pointer lines, and turn-boundary recall that pushes whole relevant rows after
compaction. Residual risk: a model that ignores pointers loses inline access (retrievable,
not gone).

**OpenCode support is REAL, not marketing** — verified in code and live-fire tested upstream:
- `src/adapters/opencode.ts` maps OpenCode's native plugin events (`context`, `prompt`,
  `execute.before`, `execute.after`, `compaction`, `step-finish`) to canonical hook events;
  handles OpenCode 1.19 (`bash` tool) and 2.x (`shell` tool).
- `opencode/plugin.js` registers tools via `ctx.tool.transform` and hooks via
  `ctx.tool.hook` / `ctx.session.hook` / `ctx.event.subscribe` (OpenCode 2.x plugin API),
  and exports `server` for the OpenCode 1.19 MCP route.
- Upstream live-fire evidence (docs/install/opencode.md): OpenCode 1.19.4/1.19.5 and 2.2.5,
  `cat big.log` (192 KB) replaced with a 160-byte `ctx_execute` redirect; model request listed
  `ctx_execute`, `ctx_search`, `ctx_stats`.

## Requirements

- Node.js >= 24.15.0 (`engines` in package.json; uses `node:sqlite`).
- OpenCode 2.x (`@opencode/cli`, binary `opencode`) or OpenCode 1.19.x (`opencode-ai`).
- Data lives in `~/.context-mode` (index DB, backups). Never `rm -rf` it blindly — reports
  and backups live there.

## Install (OpenCode)

Preferred (OpenCode 2.x):

```sh
opencode plugin add context-mode
```

OpenCode 1.19:

```sh
opencode plugin context-mode --global
```

Offline / vendored alternative (this folder): install the package from this directory into
OpenCode's config prefix so the `plugin` list entry `context-mode` resolves:

```sh
npm i --prefix ~/.config/opencode /path/to/this/folder
# then ensure "context-mode" is in the "plugin" array of ~/.config/opencode/opencode.json
```

Note: OpenCode 2 refuses a file path as a plugin entry — it must resolve as a package name.
Do NOT add both a bare-name entry and a path entry: the plugin then loads twice and every
hook fires twice (upstream doctor check D5b).

Fallback setup/repair (needs the npm-global CLI; `cli.mjs` here provides it if installed):

```sh
context-mode setup --yes --agents opencode   # writes mcp + plugin entry + skills, backs up first
context-mode doctor --agents opencode        # 11 checks (D1..D11) incl. hook round trip, DB, index
```

## Verify

```sh
context-mode doctor --agents opencode
opencode mcp list --standalone    # OpenCode 2 ("context-mode" must show connected)
```

Then in OpenCode run `/ctx-doctor` (skill included), make a big shell call, and check
`ctx_stats` shows savings.

## Usage in a session

- Model-facing tools: `ctx_execute`, `ctx_batch`, `ctx_index`, `ctx_search`, `ctx_resume`,
  `ctx_stats`, `ctx_doctor`, `ctx_upgrade`, `ctx_purge`.
- Skills (user-invoked): `/ctx-stats` (savings report), `/ctx-doctor` (health table),
  `/ctx-upgrade` (update + verify). Frontmatter carries `disable-model-invocation: true`
  (Claude Code field; OpenCode ignores unknown keys — harmless).
- Security policy: user deny/ask rules are read from Claude Code settings files when present;
  OpenCode permission rules apply to `ctx_*` tools on builds that expose `ctx.permission.assert`.

## Remove

```sh
opencode plugin remove context-mode              # OpenCode 2
context-mode setup --remove --agents opencode    # OpenCode 1.19, then drop the entry from "plugin"
```

## Files in this vendored copy

| File | Role |
|---|---|
| `opencode/plugin.js` | The plugin bundle (OpenCode 2 in-process hooks + tools; OpenCode 1.19 `server` export). 1.77 MB prebuilt esbuild-style bundle of the repo's `src/`. |
| `cli.mjs` | `context-mode` CLI: doctor / setup / upgrade / statusline. Self-contained (node builtins only). |
| `run.mjs`, `search.mjs` | Sandbox run wrapper + search twin, resolved by the plugin as siblings of its own directory (`dirname(process.argv[1])`) — keep them next to `opencode/`'s parent, i.e. at package root as here. Identical content upstream. |
| `package.json` | npm package manifest v2.2.25 (`main`/`exports` -> `./opencode/plugin.js`; bin -> `cli.mjs`). |
| `skills/` | Three OpenCode-usable skills (generic `ctx_*` names). |
| `SHA256SUMS` | Upstream integrity list. Verify only the lines for files present here: `sha256sum -c` will report missing-file failures for host files we did not copy (hook.mjs, server.mjs, other agents' wiring). |
| `LICENSE` | Elastic-2.0 (upstream license). |

Caveats: prebuilt bundles — trust them via `SHA256SUMS` (bundle stamps upstream commit
`31c3f31904715e4820e76460a7a8beb90e0114e6`); source lives in the upstream repo `src/` if you
need to audit or rebuild. `server.mjs` (2.2 MB) was deliberately NOT copied: the package's
`exports["./server"]` points at `opencode/plugin.js`, so it is dead weight for OpenCode.
