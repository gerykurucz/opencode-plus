# Install — code-review-graph-mcp

1. `uv tool install code-review-graph` (or `pipx install` / `pip install`)
2. `code-review-graph build` in the repo root — builds the local SQLite graph
3. `code-review-graph install --platform opencode` — registers MCP entry + hooks
4. `code-review-graph update` as you work (re-parses only changed files)

The seven bundled skills (`build-graph`, `debug-issue`, `explore-codebase`, `refactor-safely`, `review-changes`, `review-delta`, `review-pr`) install with the platform command and are loadable via `@skill-id`. See `SKILL.md` for honesty notes.
