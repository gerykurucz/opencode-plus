# OpenCode Skills Collection

Curated, OpenCode-format skills collected by 10 parallel collector agents from the
25 repos in `../agent-skills/`. Strict selection: only skills that make an OpenCode
agent write better/faster code, reduce tokens/context, or work faster during a coding
session. Source repos were never modified and never copied wholesale.

**365 skills · 10 collections · every skill is `<skill-id>/SKILL.md` + supporting files**
(frontmatter `name`/`description` verified, IDs unique tree-wide, kebab-case).

## Collections

| Directory | Skills | Source | Highlights |
|---|---|---|---|
| `awesome-muse-coding/` | 76 | awesome-muse-skills-main | context-diet (token budgets), code-complete, debugging-pro/test-fixing/test-detect trio, clean-code/architecture |
| `claude-skills-collection/` | 65 | Claude-Skills-main | context-engine (context windows), code-reviewer, focused-fix + bug-diagnosis, tech-debt-tracker, senior-* family |
| `ecc-skills/` | 53 | ECC-main | parallel-execution-optimizer, strategic-compact (token reduction), tdd-workflow, inherit-legacy-style, verification-loop |
| `factory-speckit-100x/` | 11 | 100x-engineer + spec-kit + ai-factory + skillpack | unslop-text, property-model-checking, speckit-workflow, aif-architecture (4.2k-line KB), aif-skills-audit |
| `gstack-skills/` | 14 | gstack-main | gstack-review, gstack-plan, test-audit, careful (destructive-command guardrails), digital-twin |
| `memory-awesome-claude/` | 13 | agentmemory-main + awesome-claude-skills-master | agentmemory-setup (OpenCode integration), memory loop (recall/remember/forget/lesson), mcp-builder-2, webapp-testing, commit-context |
| `pm-uux-godot-smallmix/` | 77 | pm + ui-ux-pro-max + GodotPrompter + agent-skills-main | ui-ux-pro-max (BM25 corpus CLI), constraint-driven-development, 56 Godot + 14 Qt coding skills, doubt-driven-development |
| `skills-main-collection/` | 35 | skills-main + andrej-karpathy-skills-main | karpathy-guidelines, harness-audit, diagnosing-bugs, wondelai engineering pack, code-review |
| `taste-skill-collection/` | 1 (+15 subskills) | taste-skill-main | design-taste-frontend: headless-Chrome visual inspection, perf gates, 16 generator tools |
| `vibe-skillnet-smallpacks/` | 20 | Vibe + SkillNet + superpowers + agent-rules-books + one-skill | superpowers core trio, deslop, planning-with-files, property-based-testing, refactoring-guru |

## Each collection has `.manifest.md`

Dot-prefixed (skipped by OpenCode discovery) and lists every skill:
id → source path → what it does → converted?, plus Convertable-skipped and Excluded
sections with reasons.

## Convertable notes

Skills found in non-OpenCode formats (Claude Code hooks, `.cursorrules`, rule packs,
raw prompt files) were converted to `SKILL.md` with `name`/`description` frontmatter,
harness machinery stripped, and relative paths kept. Skills too platform-locked to
work in OpenCode were left out and are documented under "Convertable-skipped" in the
respective manifests.

## Wiring into OpenCode

Add this directory as a skills source in `opencode.json(c)`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["./opencode-skills"]
}
```

Or copy individual collections into `~/.config/opencode/skills/` / `.opencode/skills/`.