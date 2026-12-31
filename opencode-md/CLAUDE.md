# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

<!-- Setup: copy to repo root as CLAUDE.md, next to AGENTS.md.
     Keep this file THIN: put project rules in AGENTS.md (single source of
     truth) and only Claude-specific deltas below the import. -->

@AGENTS.md

<!-- Fallback for tools/environments that don't expand imports:
     read AGENTS.md at the repository root first and follow it as the
     primary instruction set for this repo. -->

## Claude Code specifics

<!-- OPTIONAL: include only deltas that are true for your setup. Delete the rest. -->

- For multi-phase work, use plan mode first and get the plan approved before
  editing; use subagents for broad exploration so the main context stays lean.
- Prefer dedicated file/search tools over shell equivalents (cat/grep/sed).
- When spawning subagents, pass the relevant conventions from AGENTS.md into
  their prompt — subagents do not inherit this file automatically.
- Project skills/commands, if any, live in <this tool's skills/commands
  directory> and are listed in AGENTS.md; don't duplicate their instructions here.

<!-- Do NOT copy AGENTS.md content here. Drift between files is how
     instructions rot: edit AGENTS.md, and this wrapper stays correct. -->
