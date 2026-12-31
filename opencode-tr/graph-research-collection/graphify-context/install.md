# Install — graphify-context

1. `uv tool install graphifyy` (or `pipx install graphifyy` / `pip install graphifyy`)
2. `graphify . --no-viz` in the repo root — builds `graphify-out/graph.json` (code-only; no API key needed)
3. `graphify install --platform opencode` — registers the OpenCode integration
4. Re-run `graphify . --update` as you work (parses only changed files)

The upstream skill also supports `--project` for a per-repo install. See `SKILL.md` for the full query surface and honesty notes.
