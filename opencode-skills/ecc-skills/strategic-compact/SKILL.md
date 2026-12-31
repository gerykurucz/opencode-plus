---
name: strategic-compact
description: Suggests manual context compaction at logical intervals to preserve context through task phases rather than arbitrary auto-compaction. Use when a session is approaching a context limit and a task phase is a natural place to compact.
---

# Strategic Compact Skill

Compact context at strategic points in your workflow — phase boundaries — rather
than relying on arbitrary auto-compaction that may fire mid-implementation.

## When to Activate

- The session is approaching the context window limit
- A task phase just finished (research done, plan written, feature merged)
- You are about to switch to an unrelated task
- Auto-compaction feels like it destroyed useful working state

## When NOT to Activate

- Mid-implementation, when variable names, file paths, and partial state matter
- Right after reading the files you are about to edit
- When remaining context is clearly sufficient for the next step

## How It Works

Two signals tell you the session is under pressure:

1. **Context size (primary)** — a few large file reads or tool responses can fill
   the window quickly. Watch reported token usage in your harness's status output.
2. **Tool-call count (secondary)** — a weak proxy on its own; many tiny calls can
   cross a high count with a near-empty window.

Prefer compaction when context size is high AND the current phase just produced a
durable artifact (a plan file, a commit, a written summary).

## Compaction Decision Guide

Use this table to decide when to compact:

| Phase Transition | Compact? | Why |
|-----------------|----------|-----|
| Research → Planning | Yes | Research context is bulky; plan is the distilled output |
| Planning → Implementation | Yes | Plan is written down (a file, or the task list if you have one); free up context for code |
| Implementation → Testing | Maybe | Keep if tests reference recent code; compact if switching focus |
| Debugging → Next feature | Yes | Debug traces pollute context for unrelated work |
| Mid-implementation | No | Losing variable names, file paths, and partial state is costly |
| After a failed approach | Yes | Clear the dead-end reasoning before trying a new approach |

## What Survives Compaction

| Persists | Lost |
|----------|------|
| Project instruction files (AGENTS.md, rules) | Intermediate reasoning and analysis |
| Files on disk | File contents you previously read |
| Git state (commits, branches) | Multi-step conversation context |
| The task/todo list (if your harness has one) | Tool call history and counts |
| | Nuanced user preferences stated verbally |

> ### Don't rely on the task list surviving — write state to files
>
> "My todo list survives compaction" is a reason people compact *instead of*
> writing state down. If the harness lacks todo tools, or compaction drops the
> list, the plan is simply gone. **Write the plan to a file before compacting** —
> a file persists everywhere. Treat the task list as a convenience, never as your
> durable record.

## Best Practices

1. **Compact after planning** — Once the plan is finalized **and written to a file**, compact to start fresh
2. **Compact after debugging** — Clear error-resolution context before continuing
3. **Don't compact mid-implementation** — Preserve context for related changes
4. **Write before compacting** — Save important context to files before compacting
5. **Use a compaction summary** — If your harness supports a custom message with `/compact`, add focus: `/compact Focus on implementing auth middleware next`

## Token Optimization Patterns

### Trigger-Table Lazy Loading
Instead of loading full skill content at session start, use a trigger table that maps keywords to skill paths. Skills load only when triggered, reducing baseline context:

| Trigger | Skill | Load When |
|---------|-------|-----------|
| "test", "tdd", "coverage" | tdd-workflow | User mentions testing |
| "security", "auth", "xss" | security-review | Security-related work |
| "deploy", "ci/cd" | deployment-patterns | Deployment context |

### Context Composition Awareness
Monitor what's consuming your context window:
- **Always-loaded instruction files** — keep lean
- **Loaded skills** — each skill adds 1-5K tokens
- **Conversation history** — grows with each exchange
- **Tool results** — file reads, search results add bulk

### Duplicate Instruction Detection
Common sources of duplicate context:
- Same rules in both global and project instruction files
- Skills that repeat instruction-file content
- Multiple skills covering overlapping domains
