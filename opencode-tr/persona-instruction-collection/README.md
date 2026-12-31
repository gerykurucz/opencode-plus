# Persona & instruction collection — token reduction without quality loss

Collected by agent 5 from two token-reducer repos
(`token-reducers/caveman-main`, `token-reducers/ponytail-main`).
Strict filter: only mechanisms that are lossless or quality-preserving;
mechanisms verified in code, not README claims.

## Contents

| Folder | What | Source |
|---|---|---|
| `ponytail/` | Anti-over-engineering persona, already OpenCode-native (plugin + skills + commands). ~45% fewer output tokens, −26% cost, quality flat-or-better in a 585-session benchmark. | ponytail-main |
| `caveman/native-core/` | ~560-token "build simplest complete system, stop when satisfied" core (converted to skill `lean-core`). | caveman-main |
| `caveman/task-skills/` | Six per-task process disciplines: investigate-first, lean-build, surgical-patch, safe-refactor, migration, verify-and-stop. | caveman-main |
| `caveman/voice/` | Terse-answer voice rules (caveman, ultracave) with strong never-cut guardrails. | caveman-main |
| `caveman/explore-fastcontext/`, `caveman/agents/` | Context-isolated locator/reviewer/builder subagent prompts (compact citation output keeps main context small). | caveman-main |
| `caveman/caveman-compress/` | Memory-file compression: ~33% fewer input tokens per turn for long sessions; code/paths/numbers preserved exactly; backups kept. | caveman-main |
| `caveman/mcp-opencode-snippet.md` | OpenCode MCP config for reversible engine compression (read caveats). | caveman-main |

Read `ponytail/NOTES.md` and `caveman/NOTES.md` for registration, verified
mechanisms, and quality risks. `.manifest.md` has the full collected /
convertable-skipped / excluded ledger.

## Two rules for the boss

1. **Pick ONE always-on simplicity core.** Ponytail's persona and caveman's
   lean-core say overlapping things (~720 + ~560 tokens). Running both is
   redundant token spend. Ponytail is the stronger package for coding
   sessions (benchmark-backed, includes review/audit/debt workflows);
   lean-core is the lighter pick if you want minimal injection.
2. **A/B before trusting any voice/compression number.** Both repos document
   their own net-negative cases (short sessions, per-request billing). The
   savings compounds in long coding sessions with cached system prompts —
   measure your own billed totals, per caveman's own HONEST-NUMBERS rule.