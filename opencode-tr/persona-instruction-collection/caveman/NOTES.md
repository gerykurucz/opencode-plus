# Caveman for OpenCode — notes

Caveman is six mechanisms ("rocks"). Only the ones that are lossless or
quality-preserving were collected; the rest are excluded in `.manifest.md`
(notably: Auto model routing — quality gap unresolved by Caveman's own
admission; Blocks — separate pre-release repo).

## What is in this folder

```
caveman/
  native-core/SKILL.md        CONVERTED: "lean-core" skill (was skills/native/native-core.md,
                              no frontmatter). ~560 tokens, budget verified in
                              skills/generated/opencode/pack.json.
  task-skills/                VERBATIM (already OpenCode skill format):
                              investigate-first, lean-build, migration,
                              safe-refactor, surgical-patch, verify-and-stop
                              (~175–240 tokens each).
  voice/caveman/SKILL.md      VERBATIM: terse-answer voice rules (4.7 KB).
  voice/ultracave/SKILL.md    VERBATIM: maximum-compression voice (2.5 KB,
                              disable-model-invocation: explicit only).
  explore-fastcontext/SKILL.md CONVERTED: read-only locator subagent prompt
                              (Claude Code subagent frontmatter stripped).
  agents/cavecrew-*.md        CONVERTED: builder/investigator/reviewer
                              subagent prompts → OpenCode agent format
                              (mode: subagent added; model: haiku removed).
  caveman-compress/           VERBATIM: SKILL.md + README.md + scripts/
                              (7 Python files: cli, compress, detect,
                              validate, benchmark, __main__, __init__).
  mcp-opencode-snippet.md     CONVERTED: opencode.json "mcp" config for the
                              caveman-mcp compression server + caveats.
```

OpenCode support is REAL, not marketing: `skills/generated/opencode/pack.json`
targets `experimental.chat.system.transform` (core) + `chat.message` (task
skills) — documented OpenCode plugin hooks. The pack file itself is data for
the Caveman Code app runtime, so it was cited, not collected; the skills and
core it packages are collected here in skill form.

## How to use

1. **lean-core** (always-on simplicity): OpenCode skills load on demand, but
   this core is designed to be always on. Two options:
   - paste its body into project `AGENTS.md` (or your global instructions);
   - or register it as a skill and let it trigger on coding tasks.
   Either way it is ~560 tokens and prevents overbuilding + over-verification.
2. **task-skills**: register as skills (folder per skill, already correct
   frontmatter). They activate per task type: investigate before editing
   (unknown causes), surgical-patch (bugfixes), lean-build (features),
   safe-refactor, migration, verify-and-stop (validation-only tasks). The
   biggest token saver here is `verify-and-stop`: it stops the endless
   "run more checks / add more polish" loop the moment acceptance passes.
3. **voice** (`/caveman`, `/ultracave` on; `stop caveman` off): opt-in terse
   answer style. Guardrails are strong: negations (not/never/no/only) never
   dropped, code/commands/paths/numbers verbatim, clarity beats compression,
   plain sentences for security warnings, irreversible actions, confused
   users, and anything persisted outside chat.
4. **explore-fastcontext / cavecrew agents**: register as OpenCode subagents
   (task tool). Value = context isolation + compact citation output, so
   exploration reads never enter the main context. The solver must verify
   citations before acting on them. Set your own model — the source pinned
   `haiku` for cost; that pin was removed here because a weak locator model
   can miss relevant code.
5. **caveman-compress**: compresses memory/instruction files (CLAUDE.md,
   AGENTS.md, todos) to cut input tokens on EVERY turn those files are read.
   Needs `python3`; the provider can be configured (`opencode` is a supported
   provider). Refuses secret-looking files before reading; validates output
   structurally; keeps human-readable backups out-of-tree.
6. **MCP snippet**: see `mcp-opencode-snippet.md` — read its caveats first
   (first-run binary download; lossy-but-reversible; the 42.9% figure is the
   proxy path, not this MCP path).

## Verified mechanism + honest numbers (from source docs)

`docs/HONEST-NUMBERS.md` (source repo) is unusually candid — key facts:

- Voice rules cost ~1,160 input tokens; output reduction vs an
  "Answer concisely" baseline: caveman 3%, ultracave 35% (n=10, single run).
  JetBrains A/B (86 real coding tasks): 8.5% fewer output tokens, **no
  measurable quality loss (p = 0.82)**.
- Caveman's own net-negative cases: terse coding Q&A where fixed prompt
  overhead exceeds the reduction; per-request/credit billing (Copilot);
  sessions where rule re-injection/retries overwhelm savings. Their rule of
  thumb: A/B provider-billed totals; if net-negative, turn it off.
- caveman-compress: 33.2% total input reduction across five fixtures
  (22.8–49.1% per file). The repo publishes **no general quality-equivalence
  claim** — compression is rule-based (filler/articles/hedging out; code,
  paths, numbers, structure, headings preserved exactly), not semantic
  summarization, but treat it as lossy-on-prose with backups.
- Engine: lossy but reversible (original bytes stored locally, retrieval
  handles), fail-closed to pass-through when unparsable or not smaller.
- Adobe Research cited finding: caveman-ING THE USER'S PROMPT makes answers
  worse — caveman never rewrites user prompts. Only agent output style and
  agent-read input are affected.

## Quality risks

- Voice skills: low risk per the guardrails + JetBrains result, but savings
  are modest for the base level; ultracave (35%) has no separate published
  quality eval — treat as higher-risk/higher-reward.
- lean-core + task-skills: quality-preserving by construction (explicit
  never-cut list: trust-boundary validation, security, data-loss prevention,
  error handling, accessibility, migration safety, concurrency protection,
  required tests). They SAVE tokens by stopping early and skipping
  unrequested polish — which is the correct behavior, not under-delivery.
- Do not run ponytail and lean-core as two always-on cores simultaneously
  (redundant, ~1.4 KB of overlapping instructions); pick one.