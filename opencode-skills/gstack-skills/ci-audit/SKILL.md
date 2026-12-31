---
name: ci-audit
description: "Audit GitHub Actions workflows for speed, critical path, cache, concurrency, runner spend and cost regressions. Use when CI is slow, expensive or flaky."
---
<!-- Adapted for OpenCode from gstack's /ci-audit skill (garrytan/gstack, MIT); the gstack-ci-audit binary is replaced by direct inspection of the repo's own workflows. -->

# CI-audit — CI speed, critical path, and cost audit

Audit GitHub Actions workflows, PR wall-clock critical paths, runner-minute
trends, and CI scripts by reading the repo's own files (and optionally live run
history through `gh`).

**HARD GATE:** Report-only by default. Do NOT edit workflows, scripts, or
provider configs unless the user explicitly asks you to apply fixes.

## 1. Inventory

```bash
ls .github/workflows/ 2>/dev/null
git ls-files | grep -E '(^|/)(\.github/workflows/|ci/|\.gitlab-ci|Jenkinsfile|azure-pipelines)' | head -40
```

Read every workflow file end to end, plus the CI scripts they call. When live
history helps (timing, cache hit rates, failure waste) and `gh` is available
(`gh auth status`), pull recent runs: `gh run list --limit 50 --json
databaseId,name,headBranch,event,conclusion,createdAt,updatedAt`. Never guess
numbers you did not read from a file or an API response.

## 2. Checks (CI-00..CI-14)

Verify each candidate against the actual workflow files; report only what the
evidence shows, with `file:line`.

**Cost & reliability (CI-00..CI-09):**
- `CI-00` weekly minute/spend jump (`>=+25%` vs 4-week median) — needs run history.
- `CI-01` premium/`>=32 vCPU` runners and billing-rate divergence (`>=1.15x`).
- `CI-02` redundant PR dispatches (`>1.5x` runs for the same change).
- `CI-03a/b/c` actions/cache reuse hit rate (`<70%`), ~10 GB cache churn, volatile cache keys.
- `CI-04` sleeps/polls on paid `>=8 vCPU` runners (`high`) & standard PR runners (`medium`).
- `CI-05` free standard-runner eligibility (public repos only).
- `CI-06` missing/broken PR `concurrency` (duplicate runs for one PR).
- `CI-07` `>15%` fail/cancel waste — needs run history.
- `CI-08` CI script pagination/silent-zero bugs.
- `CI-09a/b/c` ephemeral VM defaults/GC/TTL, live aged VMs, 90d billing-alert attestation.

**Speed & critical path (CI-10..CI-14):**
- `CI-10` — Full `fetch-depth: 0` checkout on PR jobs (recommends shallow single-ref fetch instead of `blob:none` for offline blob readers).
- `CI-11` — Missing/invalid `timeout-minutes` (`high` on paid/non-standard runners, `medium` on free runners).
- `CI-12` — Pure lint/format/typecheck job serialized behind heavy build/test without outputs/result/artifacts (an inspection lead: note any implicit skip/failure gating).
- `CI-13` — Runtime unsharded long-pole job (`p50 > 90s`) or explicit-axis shard skew (`>1.5x` and `>=15s` tail, same OS; abstains on version matrices) — needs run history.
- `CI-14` — Static uncached non-fast installs (exempts `bun`/`uv`/`RUNNER_TEMP`) + runtime PR cache-save tax (`>=15s`); a slow cache restore stays a non-blocking lead (no hit rate or pays-for-itself verdict is inferred).

## 3. Reporting

- Lead with the findings that cost the most runner-minutes or wall-clock, each
  with severity (`high`/`medium`/`low`), evidence (`file:line` or a run URL),
  and the smallest fix.
- Cite measured wall time and each bottleneck's critical-path share; the tool
  estimates no "seconds saved" — neither do you. State `estimated`,
  `lower_bound`, or `unverified` caveats plainly, and mark any check you could
  not verify (no run history, no billing access) as unchecked.
- Say which checks were statically verifiable from files alone and which needed
  live history.
- Wait for approval before editing files.
