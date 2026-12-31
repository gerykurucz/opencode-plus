#!/usr/bin/env python3
"""Collapse repeated lines in log/command output to save context tokens.

Adapted from token-reducer's ``LogHandler.compress_logs`` (MIT,
token-reducers/token-reducer-master/handlers/logs.py), with every lossy
part removed: no error-only extraction, no level summaries, no 100-char
truncation. Only order-preserving repetition collapsing remains.

What it does
------------
- Reads lines from files (or stdin).
- By default, timestamps are normalized to ``[TS]`` for *matching* only, so
  the same message recurring at different times collapses into one entry.
  The first occurrence keeps its original line (real timestamp included),
  annotated with ``(seen Nx)``. Pass ``--exact`` to require byte-identical
  lines instead.
- A line seen >= ``--min-repeat`` times (default 2) is emitted once with a
  count annotation; later duplicates are dropped. Blank lines are dropped.
- Original order of first occurrences is preserved.
- A one-line savings report goes to stderr (never pollutes stdout).

Why it is quality-preserving
----------------------------
Repeated identical (or timestamp-only-differing) log lines carry no
information beyond their first occurrence plus a count. The model keeps:
the message text, the first occurrence with its real timestamp, the total
count, and every unique line in order. Nothing else is removed.

Usage
-----
    log_dedup.py build.log test-output.txt
    make test 2>&1 | log_dedup.py
    log_dedup.py --exact --min-repeat 3 server.log

To preserve the original command's exit code (recommended for test runs):

    pytest > /tmp/out.log 2>&1; echo "exit=$?"; log_dedup.py /tmp/out.log
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter

# Timestamp forms seen in common log output (full date-time, time-only).
# Used only for grouping; the emitted first occurrence keeps its original text.
_TS_FULL = re.compile(
    r"\[?\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?\]?"
)
_TS_TIME = re.compile(r"\b\d{2}:\d{2}:\d{2}(?:\.\d+)?\b")


def _match_key(line: str, exact: bool) -> str:
    if exact:
        return line
    line = _TS_FULL.sub("[TS]", line)
    line = _TS_TIME.sub("[TS]", line)
    return line


def dedup(lines: list[str], min_repeat: int, exact: bool) -> tuple[list[str], int]:
    """Return (collapsed_lines, original_non_blank_count)."""
    kept_originals: list[str] = []
    keys: list[str] = []
    for line in lines:
        if not line.strip():
            continue
        kept_originals.append(line)
        keys.append(_match_key(line, exact))

    counts = Counter(keys)
    # First position of each key, so we can decide per-group whether
    # collapsing actually shrinks the text: for very short repeated lines
    # the "(seen Nx)" annotation could ADD tokens. The tool must never
    # make output bigger — such groups pass through untouched.
    first_pos: dict[str, int] = {}
    for i, key in enumerate(keys):
        first_pos.setdefault(key, i)

    out: list[str] = []
    for i, (original, key) in enumerate(zip(kept_originals, keys)):
        count = counts[key]
        if count < min_repeat:
            out.append(original)
        elif first_pos[key] != i:
            # A duplicate: keep it only if its group does not collapse.
            if not _collapses_smaller(original, count):
                out.append(original)
        elif _collapses_smaller(original, count):
            out.append(f"{original} (seen {count}x)")
        else:
            out.append(original)  # first copy kept verbatim; duplicates kept too
    return out, len(kept_originals)


def _collapses_smaller(line: str, count: int) -> bool:
    """True when 'line (seen Nx)' is shorter than all `count` copies + newlines."""
    annotated = len(line) + len(f" (seen {count}x)")
    unannotated = count * len(line) + (count - 1)  # copies joined by newlines
    return annotated < unannotated


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Collapse repeated log lines to save tokens (lossless: first "
        "occurrence + count kept, order preserved).",
    )
    parser.add_argument("files", nargs="*", help="log files (default: stdin)")
    parser.add_argument(
        "--min-repeat",
        type=int,
        default=2,
        metavar="N",
        help="collapse a line only when seen at least N times (default: 2)",
    )
    parser.add_argument(
        "--exact",
        action="store_true",
        help="collapse only byte-identical lines (do not normalize timestamps)",
    )
    args = parser.parse_args()

    if args.min_repeat < 2:
        parser.error("--min-repeat must be >= 2")

    if args.files:
        try:
            text = "\n".join(
                open(path, encoding="utf-8", errors="replace").read() for path in args.files
            )
        except OSError as exc:
            print(f"log-dedup: {exc}", file=sys.stderr)
            return 2
    else:
        text = sys.stdin.read()

    collapsed, original_count = dedup(text.splitlines(), args.min_repeat, args.exact)
    sys.stdout.write("\n".join(collapsed) + ("\n" if collapsed else ""))

    saved_chars = sum(len(line) for line in text.splitlines()) - sum(
        len(line) for line in collapsed
    )
    print(
        f"# log-dedup: {original_count} non-blank lines -> {len(collapsed)} "
        f"({100 * max(0, saved_chars) // max(1, sum(len(l) for l in text.splitlines())) or 0}% smaller)",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())