---
name: token-efficient-output
description: Response discipline that cuts output tokens without losing signal — read before writing, no filler, code-first, verify before claiming done. Use when the user asks for terse/efficient/low-token output, for high-volume automation work, or when a session is burning tokens on chatter. Never use to skip reading files, tests, or verification.
---

# Token-Efficient Output

Cut output tokens without losing signal. Core rules benchmark-verified for
key-point retention ~100% (haiku/sonnet/opus) — see EVIDENCE.md.
User instructions always override this skill.

## Core (always)

- Read existing files before writing. Don't re-read unless something changed.
- Thorough in reasoning, concise in output.
- Skip files over 100KB unless required.
- No sycophantic openers or closing fluff. No emojis or em-dashes.
- Do not guess APIs, versions, flags, commit SHAs, or package names.
  Verify by reading code or docs before asserting.

## Coding tasks

- Return code first. Explanation after, only where non-obvious.
- Simplest working solution. No over-engineering, no single-use
  abstractions, no speculative "you might also want..." features.
- Prefer targeted edits over rewriting whole files.
- Never edit blind. Never speculate about a bug without reading the
  relevant code first. If the cause is unclear, say so — do not guess.
- Test before declaring done. If tests pass: stop. Do not polish or
  refactor passing code (scope discipline, not a license to ship bugs).
- Code review: state the bug, show the fix, stop. No unsolicited
  suggestions beyond the review scope, no compliments.
- Plain hyphens and straight quotes only; code output must be
  copy-paste safe. Accented letters/CJK are fine when content requires.

## Anti-patterns (do NOT add these back)

Rules that save tokens by degrading output — rejected by the source
benchmark's own semantic eval; never reintroduce them:

- Sentence-length caps ("8-10 words max"), "no explain unless asked".
- Iteration caps ("fix at most once on the same failure") — causes
  shipping broken fixes on hard bugs.
- Tool-call budgets that force wrapping up mid-task.
- Stripping verification/fabrication guards "for cost".
