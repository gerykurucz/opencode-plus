# Contributing to <PROJECT_NAME>

<!-- Universal template · opencode-plus/opencode-md
     Developer workflow. Command examples MUST stay in sync with
     AGENTS.md §2/§5 — when commands change, update both (or have this
     file link to AGENTS.md and keep only the delta). -->

## Getting started

Prerequisites (exact versions matter — agents and CI use the same):

| Tool | Version | Why |
|---|---|---|
| <tool> | <version> | <why it's needed> |
| <tool> | <pinned version> | <why it's needed> |

Setup:

```bash
<INSTALL_CMD>
<copy example env/config file if this repo provides one; never commit real secrets>
<DEV_CMD>
```

## Development workflow

```bash
<TEST_ALL_CMD>
<LINT_CMD>
<TYPECHECK_CMD>
<FORMAT_CMD>     # run before committing
```

- Branch from `<main/default branch>`; one problem per PR.
- Match the style of surrounding code — formatter/linter errors are
  failures, not suggestions. See `AGENTS.md` §4 for conventions.
- Add or update tests for every behavior change; run the targeted tests
  while iterating and the full gate (`<FULL_GATE_CMD>`) before opening a PR.

## Making changes

1. **Check first**: search existing issues and PRs for the same problem
   (where this repo uses them). For anything beyond a small fix, open an
   issue (or RFC) first and align on scope — roadmap-aligned work gets
   priority review (<ROADMAP.md link>).
2. For scoped features: write or link a spec (`SPEC.md`) and derive tasks
   (`TASKS.md`) before coding.
3. Keep the diff focused: no unrelated refactors, no formatting churn.
   Note pre-existing problems you spotted instead of silently "fixing" them.
4. Update docs that describe the changed behavior in the same change.

## Pull request checklist

- [ ] Solves one problem; description explains the *problem*, then the change
- [ ] PR template completed with real specifics, if repo has one (never placeholder text)
- [ ] Tests added/updated; evidence pasted (commands run + results)
- [ ] Lint/typecheck/format clean where configured; full gate green if defined
- [ ] Docs updated where behavior changed; no secrets/generated files included
- [ ] Human-reviewed the complete diff before submitting

## Commit messages

Use this repo's commit convention:

```text
<type>(<optional scope>): <imperative summary>
<other types this repo uses>
```

## Reporting issues

- **Bugs**: include steps to reproduce, expected vs actual, versions
  (app/OS/<runtime>), and relevant logs with secrets removed.
- **Security vulnerabilities**: do NOT file publicly — use this repo's
  private security reporting channel <link> instead.
- **Features**: describe the problem and outcome, not only a proposed solution.

## Code style

<Short version or link: e.g. "Follow AGENTS.md §4. Formatter config:
<path>; naming: <pattern>; comments explain why, not what.">

## License

Contributions are licensed under <SPDX license identifier> — see `LICENSE`.
