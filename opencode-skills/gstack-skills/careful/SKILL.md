---
name: careful
description: "Destructive command guardrails: ask before SQL deletes, force-pushes, resets, clean -fdx, cloud/k8s deletes; hard-deny catastrophic shapes. Use whenever running shell commands that could lose data."
---
<!-- Adapted for OpenCode from gstack's /careful skill (garrytan/gstack, MIT); hook machinery removed, rules kept as agent behavior. -->

# Careful — Destructive Command Guardrails

Safety mode is **active**. You ask before destructive work, whatever tool runs
it. The user can approve any ask.

## SQL that deletes rows: always ask first

Get a yes before any `DELETE` with or without a `WHERE`, `DROP`, `TRUNCATE` or
`MERGE ... THEN DELETE`, through a shell, a database or MCP tool, a script or a
migration. A `WHERE` doesn't show that the rows are safe to lose.

1. Count the matching rows and check what depends on them (money owed, cascades).
2. Show the exact statement, the count and what you found, then wait. The
   original request is not the yes.
3. After a yes, run it as shown. If the statement or rows change, ask again.

`SELECT`, schema reads and `EXPLAIN` without `ANALYZE` need no ask. This rule
covers SQL anywhere you can run it — shell, database tool, MCP tool, or a file
like `psql -f cleanup.sql`: you ask, not a hook.

## What to ask before

Each command in a chain is checked on its own (`&&`, `sudo`, `xargs`,
`bash -c`). Ask before other destructive commands too. Quoted search text
(`grep 'rm -rf ~' notes.md`) is fine unless piped past plain reads.

| Ask before | Example |
|-------------|---------|
| `rm -r` of anything but scratch (see below) | `rm -rf /var/data` |
| Deleting outside the session folder: `rm`, find's delete actions, `rsync --delete`, `shred`, `unlink` | `rm -f ~/notes.txt` |
| SQL `DELETE`, with or without `WHERE`; `TRUNCATE`; `DROP TABLE`/`DATABASE` through a SQL client | `psql -c "DELETE FROM users WHERE id = 7"` |
| Force-push (`-f`, `+ref`, `--force-with-lease`); remote branch delete | `git push -f origin feature` |
| `reset --hard`, `checkout -f`/`-- paths`, `restore`, `clean -f` when there is work to lose; `stash drop`, `worktree remove --force` | `git clean -fdx` |
| History rewrites (`filter-branch`, BFG, `reflog expire --expire=now`) | |
| Database resets (`prisma migrate reset`, `dropdb`, `FLUSHALL`) | |
| Cloud deletes (`terraform destroy`, `aws`/`gcloud`/`az` delete; not dry runs) | |
| `kubectl delete`, `docker rm -f`, `docker system prune` | |

## PowerShell and cmd (Windows)

The same rules apply to any `pwsh`/`powershell`/`cmd` you launch, including
aliases and short parameters (`-r`, `-fo`) and cmd `^` escapes. Matching is
case-insensitive.

| Pattern | Example |
|---------|---------|
| `Remove-Item`/`rm`/`ri`/`del`/`erase`/`rd`/`rmdir` + `-Recurse` or `-Force` | `gci \| ri -r -fo` |
| cmd `rd /s`, `rmdir /s`, `del /s`, `erase /s` | `cmd /c rd /s /q C:\proj` |
| `Format-Volume`, `Clear-Disk`, `Clear-Content`, `[IO.Directory]::Delete`, `[IO.File]::Delete` | `Clear-Disk -Number 1` |
| `-EncodedCommand`, `iex`, `Start-Process` of a shell, `& $cmd` (can't be inspected) | `irm $url \| iex` |

**Best-effort on PowerShell.** String matching can't see a command built at
runtime. For a hard stop, also add deny rules to your harness's permission
configuration when it has one (a PowerShell parser sees aliases; a string
match does not).

## Safe exceptions

A recursive delete never asks when every target is scratch: under `/tmp/` or
`/var/tmp/`, a `$(mktemp)` variable, a relative path after `cd` into scratch, a
cache (`~/.cache`, `~/.npm`, etc.), or a build artifact
(`node_modules`, `dist`, `build`, `.next`, `.venv`, etc.). A path containing `..` is never scratch.

## HIGH tier (hard deny)

**Denied**, not asked: a recursive delete of `/`, `~`, a system folder or
`~/.ssh`-style personal folder; a force-push to `main`, `master` or the
**default branch** (`--force-with-lease` is never HIGH); a disk wipe
(`dd of=/dev/sda`, `mkfs`). Best-effort, not a policy boundary: the user can
still run it — but you never do.
