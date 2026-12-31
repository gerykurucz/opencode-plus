---
name: rtk-opencode
description: Use when shell command output is flooding the context — rtk rewrites dev commands (git, cargo, tests, linters, package managers) to filtered equivalents that keep every signal and drop noise (ANSI, progress frames, duplicate lines, prose headers). Lossless by default with byte-faithful recall recovery. Requires the rtk binary; this skill bundles the official OpenCode plugin.
---

# rtk — Rust Token Killer (OpenCode integration)

rtk is a CLI that runs your dev commands and filters their output before it
reaches the model. The OpenCode plugin below rewrites supported commands
(`git status` → `rtk git status`, etc.) transparently before execution. You
still run commands normally; the plugin mutates the command string in place.

Verified facts (read from source, not README):

- Default pipeline = `ansi` (strip escape codes, lossless) + `dedup` (collapse
  ≥3 identical adjacent lines to one + exact `[xN]` count, lossless) +
  `progress` (keep last frame of `\r`-animated output — the frames a terminal
  would erase anyway; marked lossy-but-recoverable in code).
- `rtk git status` runs `git status --porcelain -b` and reformats it: every
  file, every status code, branch and in-progress state (rebase/merge/
  cherry-pick) preserved. Reformatting, not summarizing.
- Guards: `min_size = 512` (small outputs pass through untouched) and
  `never_worse = true` (cannot be disabled; filtered output is never larger
  than raw).
- Permission-safe: the Rust side answers `{}` whenever a rewrite would change
  OpenCode's own allow/ask/deny verdict (#4195). rtk never lifts a deny,
  silences an ask, or blocks an allow.
- Fail-open: any plugin error (missing binary, timeout, non-JSON) passes the
  command through unchanged.
- Recovery: lossy methods mark their output and rtk persists the full raw
  output to a local SQLite store (lossless gzip). When output was trimmed or a
  command failed, rtk prints a hint like `[full output: rtk recall 36365b69eda6c4f1]`.
  Run `rtk recall <hash>` exactly as printed to get the byte-exact original.
  That is the whole agent interface.

## Setup (one-time, needs the rtk binary)

1. Install rtk. Prefer the Apache-2.0-only edition (hook core + every command
   filter, no BUSL engine):
   `curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | RTK_EDITION=oss sh`
   (installs to `~/.local/bin` by default). The full edition adds the
   compression engine/proxy under BUSL-1.1 — not needed for this skill.
2. Register the plugin (this skill's `plugins/rtk.ts`). Either copy it to
   `~/.config/opencode/plugins/rtk.ts`, or reference it from `opencode.json`:
   `"plugin": ["<abs-or-relative-path>/plugins/rtk.ts"]`.
   It supports OpenCode 1.18.29+ (`tool.execute.before`) and 2.x
   (`execute.before`) via one dual-shape default export. Tests:
   `node --test plugins/rtk.test.mjs`.
3. Optional: add `assets/rtk-awareness.md` (~110 tokens) to your system prompt
   or agent instructions so the model knows output is condensed and how to
   recover (`rtk bypass`, recall hints). Higher-awareness variants exist
   upstream but cost more per turn; the default one is the keep.

## Rules while working with rtk

- Do nothing special: the plugin rewrites automatically. Batch related
  commands into one call as usual.
- Treat filtered output as complete. Re-run with `rtk bypass <cmd>` only when
  the result is unusable: empty when output was clearly expected, contradicts
  its exit code, or looks garbled.
- Follow recall hints: if you see `[full output: rtk recall <hash>]`, run
  `rtk recall <hash>` before concluding anything from trimmed output.
- Per-command off switch: prefix with `RTK_DISABLED=1`.

## Assets

- `plugins/rtk.ts` — official OpenCode plugin (Apache-2.0, RTK AI Labs), thin
  shim delegating all rewrite/permission logic to `rtk hook opencode`.
- `plugins/rtk.test.mjs` — plugin tests (`node --test`).
- `assets/rtk-awareness.md` — minimal awareness directive (default level).
- `assets/methods-lossy-lossless.md` — upstream table of every compression
  method with its lossy/lossless classification, recovery path, and chains.
- `assets/rtk-default-pipeline.toml`, `assets/rtk-verbatim-diffs-pipeline.toml`
  — reference pipeline files (inert without the BUSL engine; `verbatim-diffs`
  passes `git diff`/`git show` through byte-for-byte for agents whose edit
  tools don't address lines by number).

Source: https://github.com/rtk-ai/rtk (hook core Apache-2.0; engine BUSL-1.1,
converts to Apache-2.0 on 2030-09-09). Telemetry off by default.