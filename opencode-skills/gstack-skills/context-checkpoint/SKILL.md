---
name: context-checkpoint
description: "Save a lean working-context checkpoint (active decisions, reversals, open promises) and restore it to resume where you left off. Use across sessions: save progress, restore context, where was I."
---
<!-- Adapted for OpenCode from gstack's /context-save + /context-restore skills (garrytan/gstack, MIT); merged into one file-based skill, the gstack-context-checkpoint helper replaced by plain file writes. -->

# Context checkpoint — save and restore working context

Two modes. **Save** captures a lean ~20–30 line checkpoint so a later session
resumes with zero stale decisions. **Restore** loads the latest checkpoint and
gets straight to work.

**HARD GATE:** in either mode, do NOT implement code changes. Capture or load
state only.

Checkpoints live in `.agent-context/checkpoints/` at the project root (create
the directory; suggest adding `.agent-context/` to `.gitignore`). Never store
secrets, keys or personal data in a checkpoint.

## Save mode

`save [<title>]` — infer a 3–6 word title if omitted. `list` — list checkpoint
files (name, branch, timestamp).

Write in **one fast pass** from session context — skip `git diff --stat`,
`git log`, and directory dumps (run `git status -sb` only if branch or key
modified files are not already in context).

### Step 1: Draft the lean checkpoint (~20–30 lines)

```markdown
## Working on: {3-6 word title}

### Active Decisions
- {Current binding decision, 1 line. On any change or reversal, REPLACE the old entry — never keep superseded choices here.}

### Reversals / Do-Not-Repeat
- ~~{Superseded approach or dropped choice}~~ -> {Current choice} ({short reason dropped})

### Open Promises / Next Step
1. Open. {Exact next step: concrete file, symbol, command, or pending deliverable} {(provenance marker)}

### Workspace
- Branch: `{branch}`
- Key files: `path/a`, `path/b`
```

- **Reversal hygiene:** replace changed entries in **Active Decisions** and log
  each dropped approach + reason in **Reversals / Do-Not-Repeat** so a returning
  session never regresses (`- None.` only if none).
- **Decisions & file claims:** back any claim about a concrete file's contents
  with a read/grep in this turn, or mark it `(path assumed)` under Open Promises
  for restore to verify first.
- **Remaining Work provenance:** every item starts with `Open.` (never `[done]`
  or `[executed]`) and ends with the first applicable English literal marker
  (markers stay English literals — never translate):
  1. **Writing step** (migration, sync, insert, import, mutating dialog): `(target state checked)` | `(code read)` | `(path assumed)`
  2. **Concrete path** (command, flag, config key/value, file/dir): `(path run)` + outcome | `(path read)` | `(path assumed)`
  3. **Otherwise:** none (`Open.` alone).

### Step 2: Save

Write the checkpoint to
`.agent-context/checkpoints/YYYYMMDD-HHMMSS-<3-6-word-slug>.md` with your file
tool (the slug comes from the `## Working on:` title; never interpolate titles
into a shell command). Stamp a short YAML frontmatter (`status`, `branch`,
`timestamp`). Carry forward open **Active Decisions**, **Reversals** and **Open
Promises** from the prior same-branch checkpoint when this save continues the
same work; drop items that are resolved. Never overwrite an existing
checkpoint.

## Restore mode

`restore [<title-fragment-or-number>]` — load the latest checkpoint.

1. List `.agent-context/checkpoints/*.md`. Pick the newest file whose branch
   matches the current branch; if none matches, fall back to the newest overall
   and say which branch it was saved from. With a title fragment or 1-based
   number argument, pick the match (or list candidates and ask).
2. Read the whole checkpoint. Honor **Active Decisions** and
   **Reversals / Do-Not-Repeat** immediately — they bind this session; do not
   re-litigate a recorded decision without new evidence.
3. Verify before acting: any item marked `(path assumed)` gets a read/grep
   first; a concrete path marked `(path run)` may be trusted. If the workspace
   drifted (branch changed, key files gone), say so and ask before proceeding.
4. Summarize in a few lines — what was being done, the binding decisions, the
   exact next step — then continue the work. Do not run verification loops or
   print verbose banners.

If no checkpoints exist, say so and start fresh: the first save of the session
creates the baseline.
