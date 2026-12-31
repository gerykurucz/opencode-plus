---
name: log-dedup
description: Collapse repeated lines in logs, build output, and test output before reading them into context. Use when a command or log file produces many lines and the same message recurs (repeated warnings/errors, retry loops, verbose test runners), or when asked to reduce token usage from large command output.
---

# log-dedup

Collapse repeated lines in log/command output. Lossless: the first
occurrence (with its real timestamp) plus a `(seen Nx)` count is kept for
every repeated message, original order preserved, nothing else removed.
Repeated identical lines carry no information beyond message + count.

## When to use

- A build/test/log command produced hundreds or thousands of lines and you
  are about to read them: dedup first, then read.
- Investigating recurring errors where the same message repeats per
  request/retry: you need the message and the count, not 400 copies.
- Do NOT use when line position or every occurrence matters (e.g. counting
  interleaved events, diffing two runs) — read the raw output instead.

## How to run

```bash
# File(s):
python3 scripts/log_dedup.py build.log

# Pipe (stdout stays clean; savings report goes to stderr):
make test 2>&1 | python3 scripts/log_dedup.py

# Preserve the command's exit code (recommended for test runs):
pytest > /tmp/out.log 2>&1; echo "exit=$?"; python3 scripts/log_dedup.py /tmp/out.log
```

Options: `--exact` collapse only byte-identical lines (skip timestamp
normalization); `--min-repeat N` require N occurrences before collapsing
(default 2).

## Notes

- Timestamps are normalized only for grouping: `ERROR: conn refused` at
  10:00:04 and 10:00:07 collapse into the 10:00:04 line marked `(seen 2x)`.
- Groups whose annotation would cost more tokens than the copies (very
  short lines) pass through untouched — the tool never grows output.
- Adapted from token-reducer's `LogHandler.compress_logs` (MIT) with all
  lossy features (error-only extraction, summaries, truncation) removed.