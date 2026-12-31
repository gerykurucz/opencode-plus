---
name: tokeneconomizer-opencode
description: Lossless token reduction for OpenCode sessions in repositories you work in repeatedly. Three mechanisms: micro-skills (repo facts learned from finished sessions, injected at session start — additive only, formed from repeated evidence), tool pruning (unused tool definitions left out of model requests — never information the model needs, so zero information loss), and a failure-loop guard (a redirect note when a turn loops, saving wasted turns — never stops a turn itself). Verified lossless/quality-preserving on 277 SWE-Bench tasks (18.4–30.9% lower mean cost, Pass@1 up in 4 of 5). OpenCode plugin is experimental, tested on opencode 1.19.5 and 2.2.0.
---

# TokenEconomizer — OpenCode plugin

Source: `token-reducers/TokenEconomizer-main/` (MIT license).
Collected: OpenCode plugin file `plugin/opencode/tokeneconomizer.ts` (vendored below, byte-identical to upstream) + install/registration notes.
Not copied: the Python dispatcher package (`tokeneconomizer/`, `plugin/scripts/`) — stay in the source repo; install instructions reference it by path.

## Why it passes the strict filter

- **Micro-skills**: facts enter context at session start, formed only from evidence repeated across sessions, dropped when contradicted. Additive, never removes information.
- **Tool pruning**: removes only tool definitions unused across sessions. An unused tool definition carries no information the model needs — pure, lossless token saving. Every loaded tool's definition rides every request otherwise.
- **Failure-loop guard**: a judge + redirect note on stuck turns; the turn is never stopped by the plugin. Saves turn waste, quality-neutral-or-better.
- All three protect task success (facts from repeated evidence; tools removed only after disuse; guard leaves progressing turns alone), and every action is reversible.
- Plugin fails open: dispatcher missing/slow/broken → "no change". No credentials handled.

## What is NOT collected from this repo

- `tokeneconomizer/` Python package, `plugin/scripts/`, `experiments/`, `tests/` — the dispatcher runtime; referenced, not copied (whole-repo copies are against collection rules). See install.md.
- Benchmark figures are quoted from the paper's README, attributed to it; not presented as our own measurements.

## Registration

See `install.md`. In short: keep a clone of the source repo in place, symlink or copy `plugin/opencode/tokeneconomizer.ts` into `~/.config/opencode/plugins/`, and point the plugin at the clone's dispatcher via `TE_CORE_PATH` (or `TE_PLUGIN_ROOT`).

Note: per the upstream README, **tool pruning is not yet wired for opencode** ("opencode | nothing yet" in the tool-pruning table); micro-skills and the loop guard do work on opencode. Register with `microskills=on,loopguard=on,toolprune=off` until pruning lands.
