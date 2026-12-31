# Evidence — token-efficient-output

Source: `token-reducers/claude-token-efficient-main` (MIT, drona23).
Converted from root `CLAUDE.md` (352 bytes) + quality-preserving rules of
`profiles/CLAUDE.coding.md` and `profiles/CLAUDE.benchmark.md`.

## What was measured in the source repo (code-verified, not README claims)

Harness: `benchmark/run.py` + `benchmark/eval.py` driving `claude -p`,
N=5 per cell, fresh temp dir per run, real `output_tokens` from CLI JSON.
Raw data present: `benchmark/raw-{haiku,sonnet,opus}.jsonl` (150 runs).

Token results, minimal CLAUDE.md (T1-T3,T5, excluding T4 format test):
- haiku -2%, sonnet -11%, opus -7% output tokens.
- Roughly cost-neutral on short prompts; net-positive only at high output
  volume (source's own SUMMARY.md conclusion).

Quality results (`benchmark/SEMANTIC.md`, LLM judge: accurate/complete/
key_point_hit): key-point ~100% on T1/T2/T3/T5 across all three models.
CAVEAT: T4 (generate multiple prompt versions) key-point dropped to 0-20%
under the rules — structured multi-version generation loses signal. The
skill therefore targets code/Q&A discipline, not generation formatting.

Source repo also reports (not independently verified here):
- External 3-task benchmark: all configs passed all tests; v8 config won
  at -17.4% cost ($0.935 vs $1.131). Quality gate = tests pass.
- ComputingForGeeks: -40% total tokens on one code-review task.

## Token math

Core rules ~90 tokens. As an always-on CLAUDE.md that is persistent input
cost for ~2-11% output savings (marginal). As an OpenCode on-demand skill
it costs zero until invoked — strictly better placement. The source repo's
own README warns instruction files add input tokens every turn.

## Rejected from the same repo (see ../.manifest.md)

RULES.md / CLAUDE.compressed.md (terse persona, guards stripped),
J/K/M-drona23 profiles (iteration caps, tool budgets), agents/analysis
profiles (unverified / under-explain risk), benchmark harness (not a
reduction mechanism).
