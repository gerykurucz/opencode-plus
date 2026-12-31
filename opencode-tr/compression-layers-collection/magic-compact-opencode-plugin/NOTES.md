# magic-compact OpenCode plugin — vendored, USE `/magic-trim` ONLY

Vendored from `token-reducers/magic-compact-main/packages/opencode-plugin`
(v1.2.2, upstream: github.com/aerovato/magic-compact). Source unmodified;
tests, lockfiles and the Claude Code plugin package were deliberately left out.

## Why vendored instead of npm-installed

Upstream README: **development is PAUSED** in favor of its successor
"Operator Memory" (github.com/aerovato/operator-memory). "Magic Compact
remains fully functional", but no future maintenance is guaranteed. The npm
install (`opencode plugin magic-compact --global`) may still work; vendoring
the 120K source makes this collection independent of upstream's publishing
future. If you prefer npm, the package name is `magic-compact`.

## What it is

A native OpenCode plugin (`@opencode-ai/plugin`, peer `>=1.17.9`). It registers
three slash commands via `config.command` + `command.execute.before`, a stats
event hook, and one tool (`read_omitted_content`). No proxy, no server, no
model calls except the one compaction prompt (see warning below).

## The good part: `/magic-trim [N]` — quality-preserving, verified in code

Mechanism (src/compact/prune.ts, src/storage/omission.ts, src/magic-trim.ts):

- Targets **completed tool calls** in turns older than the last N turns
  (default N=0). Assistant text/reasoning parts and user messages are
  **never touched** by trim.
- Per tool, bulky I/O is snapshotted to a per-session JSON cache
  (`<pluginStorage>/<sessionID>.json`, entries `omitted-001`, ...):
  - `write` / `apply_patch` / `edit`: input over 128 words / 1024 chars →
    input replaced with `[Omitted]` + notice carrying the content ID.
  - `bash`: command over 1024 chars → first 512 chars kept + snapshot.
  - `read` output: always replaced with a notice (contents are stale anyway;
    notice says "reread to see current contents").
  - `task` output over 512 words / 4096 chars → snapshot + notice.
  - `todowrite` / `skill` outputs → fixed short strings (state lives in tool
    state / is re-invocable, not in the transcript).
  - any other output over 128 words / 1024 chars → snapshot + notice.
- Every omission notice carries the `Content ID`; the `read_omitted_content`
  tool returns the exact original string. **Reversible = lossless
  end-to-end** (bytes on the wire are cut, information is not lost).
- A backup session is created before mutating; on any failure the backup is
  restored (createBackup/applyBackup wired in magic-trim.ts; implementation in
  compact/session.ts, not line-audited).
- Idempotent: trimmed parts are tagged `metadata.magicCompact.trimmed` and
  skipped on later runs; already-compacted turns are honored via boundary
  markers.

Quality-preserving verdict: **yes**, with two honest caveats:
1. The model must choose to reread/retrieve. Notices are explicit about this
   ("If necessary, reread file...", tool description says stale snapshots
   should only be used when a fresh tool call can't substitute) — this is the
   same tradeoff OpenCode's own compaction makes, but recoverable.
2. `read` outputs are omitted unconditionally (no size threshold). Aggressive,
   but file contents are always re-readable from disk.

Token savings: real — historical tool I/O is the dominant token sink in
long coding sessions. No benchmark here; the mechanism is deterministic
character/word thresholds.

## The bad part: `/magic-compact [N]` — LOSSY, do not use under strict criteria

`/magic-compact` builds an LLM prompt (compact/template.ts) that replaces old
**assistant turns** with ~250-word summaries (user messages verbatim, tool
calls kept). That is summarization of model reasoning: details are dropped by
design. If you want it, it's in the vendored source, but this collection's
strict criteria exclude it. `/magic-trim` + `/magic-stats` are the safe pair.

## Install / register

Option A (vendored, recommended): point OpenCode at the folder. In
`opencode.json` (per project) or `~/.config/opencode/opencode.json`:

```json
{
  "plugin": ["./path/to/compression-layers-collection/magic-compact-opencode-plugin"]
}
```

(The package `main`/`exports` resolve to `src/index.ts`; OpenCode runs TS
plugin sources directly. Deps `@opencode-ai/sdk`, `gpt-tokenizer`, `zod` come
from the plugin's own resolution — if the host doesn't resolve them, run
`npm install` once inside the folder or use option B.)

Option B (npm, upstream): `opencode plugin magic-compact --global`
(add `NPM_CONFIG_MIN_RELEASE_AGE=0` if it reports "No versions available").

## Usage

- `/magic-trim 5` — prune tool I/O older than the last 5 turns (backup taken).
- `/magic-stats` — token/cost savings report (local tokenizer + pricing table).
- `read_omitted_content` tool — agent-facing retrieval by `omitted-NNN` ID.
