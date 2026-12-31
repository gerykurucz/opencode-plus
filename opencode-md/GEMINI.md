# GEMINI.md

<!-- Setup: copy to repo root as GEMINI.md, next to AGENTS.md.
     Keep this file THIN: put project rules in AGENTS.md (single source of
     truth) and only Gemini-specific deltas below the import. -->

Follow the instructions in AGENTS.md at the repository root; it is the
primary instruction set for this repo.

@AGENTS.md

## Gemini CLI specifics

<!-- OPTIONAL: include only deltas that are true for your setup. Delete the rest. -->

- Memory/context files referenced from here (`@path`) are loaded as context:
  keep references to stable files only, not generated output.
- For large tasks, restate the plan and verification steps before editing
  (see AGENTS.md §3 "Goal-driven execution").
- Tool-specific notes (MCP servers, extensions): <config path for this
  tool; which server/tool to use for what>.

<!-- Do NOT copy AGENTS.md content here. Edit AGENTS.md instead;
     this wrapper exists so every agent reads the same rules. -->
