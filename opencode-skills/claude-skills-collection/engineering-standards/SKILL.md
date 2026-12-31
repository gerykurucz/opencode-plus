---
name: engineering-standards
description: Coding-convention pack for sessions — conventional commits, branch hygiene, code-quality and testing gates, security baselines (no hardcoded secrets, input validation), and documentation rules. Use when committing, opening PRs, writing scripts or docs, or when a repo has no stated conventions.
metadata:
  converted-from: claude-skills-collection/standards (git, quality, security, documentation packs)
---

# Engineering Standards

A compact convention pack an agent loads when it needs to write code, commits, tests,
or docs and the repository states no conventions of its own. Each reference is a full
standards document; read only the one the task needs.

## When to use

- Writing or reviewing commits, branches, tags, or release notes
- Deciding what "done" means for a change (tests, quality gates, completion criteria)
- Handling secrets, dependencies, or user input in code you are about to write
- Creating or renaming documentation files
- Adding hook-enforced checks (secret scanners, pre-commit guards) to a repo

## References

| File | Use for |
|------|---------|
| [references/git-workflow-standards.md](references/git-workflow-standards.md) | Conventional commits spec, semantic versioning, branch protection, commit types |
| [references/quality-standards.md](references/quality-standards.md) | Universal completion criteria, testing standards, Python tool quality checklist |
| [references/security-standards.md](references/security-standards.md) | No secrets in code, dependency security, input validation, secret-detection patterns |
| [references/hook-security-pattern.md](references/hook-security-pattern.md) | Hook-enforced security pattern: threat model, extending the secret scanner, when hooks fire |
| [references/documentation-standards.md](references/documentation-standards.md) | Living-docs principles, file naming conventions, structure and consistency |

## How to apply

1. Pick the reference that matches the task; do not load all five by default.
2. Treat the standards as defaults, not absolutes: when the repo already has its own
   conventions (linters, commit history, CI config), the repo wins — say so in the PR.
3. When you introduce a convention the repo lacked (e.g. conventional commits), apply
   it consistently from that point and mention the choice once.
