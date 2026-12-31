# Headroom → OpenCode integration (verified; collect with caveats)

Source: `token-reducers/headroom-main` (Rust workspace + Python package;
~86M, most of it tests/gif/sbom which were NOT collected).

OpenCode support is **real, not marketing** — verified in code:
- `plugins/opencode/` is a native OpenCode plugin (npm `headroom-opencode`,
  v0.42.x) using `@opencode-ai/plugin` + `@opencode/plugin`; dual entry for
  OpenCode 1.x (`server`) and 2.x (`setup`). ~3,900 lines incl. a 1,600-line
  transport test suite.
- `plugins/opencode/RUNTIME_PROOF.md`: recorded end-to-end run against real
  OpenCode 2.2.5 → proxy → local SSE upstream (2026-11-04).
- Python CLI has first-class OpenCode support: `headroom wrap opencode`
  (headroom/cli/wrap.py, headroom/providers/opencode/*) injects/removes the
  provider config in opencode.json(c) with backups and an unwrap path.

## Mechanism (verified in code, not README)

The plugin never rewrites the conversation itself. It re-points OpenCode's
provider wire at a **local Headroom proxy** (default `http://127.0.0.1:8787`):
- OpenCode 1.x: patches `fetch` (transport.ts) with routing decided by method
  + path shape + configured provider base URLs; hosts in `excludeHosts` go
  straight upstream, uncompressed, no telemetry.
- OpenCode 2.x: rewrites each remote model's `baseURL` to the proxy and sends
  the real upstream origin/path in headers (`x-headroom-base-url`,
  `x-headroom-original-path`, project, session token, model context window) —
  needed because 2.x captures `globalThis.fetch` before plugins run.
- The proxy (crates/headroom-proxy, or Python degraded mode) compresses
  request bodies before they reach the provider.

Compression layers, by lossiness (from crates/headroom-core/src/transforms):
1. **Lossless reformats** — json_minifier, line_runs, log_template,
   text_lines (code explicitly lists `LOSSLESS_STRATEGIES`; `terminal_cleanup`
   is deliberately excluded from that list).
2. **Deterministic structural compression + CCR** — smart_crusher (statistical
   item sampling that keeps error lines, rare statuses, outliers),
   log/search/diff offloads. CCR = "Compress-Cache-Retrieve" (ccr/mod.rs):
   *"lossy on the wire, lossless end-to-end"* — the original payload is stashed
   in a SQLite store (WAL, TTL purge) under the 24-hex-char hash that appears
   in the compressed marker; the plugin registers a `headroom_retrieve` tool
   that returns the exact original by hash.
3. **Kompress (ML)** — transforms/kompress.rs runs `chopratejas/kompress-v2-base`
   (ModernBERT fine-tune, ONNX int8) with a per-word keep/discard head
   (threshold 0.5) on prose tool outputs. Must-keep words (numbers, paths,
   flags, negations) are protected, but this is **ML word-dropping = real
   quality risk**. Also `compression_policy.rs` has a `max_lossy_ratio` knob
   (PAYG 0.45) that is plumbed but unconsumed today.

Compression applies to tool and assistant messages; user messages are left
alone by default (per skills/headroom/SKILL.md and the Python API docs).
"Never truncates history"; `protect_recent=K` leaves recent code uncompressed.

## Verdict

**Quality-preserving: yes for layers 1–2, no for layer 3.** The CCR retrieval
design is the same reversible pattern as magic-compact's omission cache, and
the codebase is unusually honest about what is lossy (explicit lossless lists,
per-auth-mode policies, parity tests). Residual risks:
- The model must call `headroom_retrieve` when it needs dropped detail; a
  miss degrades the answer. Headroom's own config comments admit a
  "wrongly-fired offload costs accuracy (LLM may not retrieve when it should)".
- **Retrieval TTL default is 30 minutes** (retrieve.ts error hint) — stale
  retrievals fail.
- Kompress is model-scored text surgery; disable it for strict-quality use.
- Operational weight: a long-running local proxy MITM-ing all provider
  traffic; Python sidecar required for the TS SDK path.

## Setup (OpenCode)

```bash
uv tool install --python 3.13 "headroom-ai[all]"   # or: pip install "headroom-ai[all]"
headroom wrap opencode                              # injects provider config, starts proxy
# unwrap later: headroom unwrap opencode (backups kept)
```

Manual route (no CLI): run `headroom proxy --port 8787`, then in opencode.json:

```json
{
  "plugin": [["headroom-opencode", { "proxyUrl": "http://127.0.0.1:8787" }]]
}
```

OpenCode 2.x style: `"plugins": [{ "package": "headroom-opencode", "options": { "proxyUrl": "..." } }]`.

Quality hardening:
- Set `excludeHosts` for any provider host you don't want compressed.
- Override the pipeline TOML (defaults embedded from
  `crates/headroom-core/config/pipeline.toml`) to keep only lossless
  reformats + CCR offloads; keep Kompress off. Thresholds in
  `[bloat.*]` are conservative by design (min_lines 50, etc.).
- `HEADROOM_OFFLINE=1` blocks update checks/telemetry beacons.

## What was NOT copied from this repo

The whole thing is npm/PyPI-distributed; copying crates/ or headroom/ Python
package would be dead weight. The plugin source itself
(`plugins/opencode/src`, 3.9K lines) was left in place at the source repo —
if the boss wants it vendored, take `src/plugin.ts`, `src/transport.ts`,
`src/retrieve.ts`, `src/provider.ts`, `src/hook-shim.ts`, `src/index.ts`,
`src/entry.opencode.ts` + `package.json` (skip *.test.ts).
