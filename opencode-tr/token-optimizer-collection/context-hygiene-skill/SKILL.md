---
name: context-hygiene
description: Lossless token-saving habits for coding sessions - no redundant file rereads, ranged reads on big files, no command thrash, lean visible output. Use at session start or when context feels tight or costs climb.
---

# Context Hygiene

Habits that cut token spend without dropping anything the model needs.
Every rule below mirrors a mechanism verified in the token-optimizer codebase
(source paths in `.manifest.md` next to this skill); none of them removes
information - they remove *redundant* information.

## 1. The file on disk is the source of truth

After an Edit/Write succeeds, do NOT reread the whole file to "check" it -
the tool result already confirms the change. If you need orientation, grep
for the symbol or read a line range. A reread of an unchanged file you
already saw costs the full file again and adds nothing.

## 2. Big files get ranged reads, never blind full reads

For files over ~40 KB (lockfiles, logs, CSV/TSV, JSON dumps, minified
bundles, generated artifacts): read head + tail, or a specific range,
first. Only expand the range if the preview says the answer is in there.
Full reads of these files are the single largest avoidable token sink in
long sessions.

## 3. Diagnose before re-running a failed command

If a command failed, change one variable, then run it. Do not execute the
same command with the same arguments a third time hoping for a different
result - that is a loop, and each repetition re-pays input tokens for
output you already have. Two identical failures in a row means: stop,
read the error, form a hypothesis.

## 4. Never trim away error and warning lines

When summarizing or filtering command output (test runs, builds, logs),
error lines, warnings, stack traces, and exit statuses are the signal -
keep them verbatim, even at the cost of keeping less of the noise around
them. Prefer `rg -n` with a tight glob over `cat` for searching; add
context lines (`-C 2`) instead of dumping whole files.

## 5. Reason fully, report leanly

Do the deep thinking; keep the visible output short. No restating the
request, no preamble, no explaining unless asked. Every output token you
skip extends the session. (This is the one rule that trades style for
tokens - it never trades correctness: never skip reasoning itself.)

## 6. What survives compaction matters more than what you read

Before the context compacts, what must survive is: file paths touched and
the intent behind each change, build/test outcomes, error patterns under
investigation, and decisions with their reasoning. Full file bodies do
not need to survive - they are on disk. So read narrowly in the first
place (rules 1-2) and there is less to lose.
