---
name: digital-twin
description: "Contract-backed headless E2E with local HTTP fakes for external APIs, webhooks, OAuth, billing, email, queues and workers — no live keys or mocks. Use when testing or verifying service boundaries."
---
<!-- Adapted for OpenCode from gstack's /digital-twin skill (garrytan/gstack, MIT); the gstack-e2e-receipt helper is replaced by the project's own test runner plus the observation discipline below. -->

# Digital-twin — Contract-backed headless E2E & local service fakes

Build deterministic headless E2E tests for external APIs, webhooks, OAuth, billing, email, queues, and workers using contract-checked local HTTP fakes ("digital twins") and observed receipts.

**Required completion gate (non-negotiable):** do NOT claim a digital-twin E2E task complete until you run the twin suite with the project's own test runner and can show, from observed requests (not test code paths): every claimed service received at least one request through its twin, at least one scenario passed with 0 failures, and 0 contract violations. A green run where a twin saw no requests (`E2E_TWIN_UNUSED`) is not a pass. Report what you verified, per service.

## 1. Boundaries (what stays mandatory)

Use twins for **external-API, webhook, worker, and CLI boundaries** — never to replace unit tests or review:

- **Keep fast unit/invariant/security tests:** parsers, auth/privacy, path confinement, Unicode, concurrency, state machines, storage.
- **Assert observable external outcomes:** at-most-once debits, zero unauthorized sends, HMAC verification, retry idempotency.
- **Reject internal mock choreography:** never assert private helpers, call order, or debug logs.
- **Keep code review and thin live smoke:** E2E receipts supplement both and waive neither.

## 2. Boundary support matrix

| Surface | Local digital-twin coverage | Still needs sandbox / browser check |
|---|---|---|
| REST/GraphQL wire requests & headers | Strong (status, auth, form/JSON, schema) | Upstream schema drift, live quotas |
| Signed webhooks, replay & idempotency | Strong (HMAC, duplicates, reordering) | Production TLS, live retry timing |
| Rate limits (`429`), `Retry-After`, retries | Strong (fault injection & backoff) | Real provider rate-limit tiers |
| Hosted OAuth UI, 3DS, redirects, TLS, fraud | Not covered (declare in `no_claim`) | Thin sandbox, browser, or live smoke |

## 3. Tool-selection router (buy before build)

1. **Tier 1 — Official simulator:** `stripe-mock`, Stripe CLI (`trigger`/`listen`), Supabase/Firebase/LocalStack.
2. **Tier 2 — Spec-driven proxy:** Prism, WireMock, Microcks, or Pact with a pinned spec under `tests/contracts/<service>/`.
3. **Tier 3 — Synthetic cassettes:** MSW, Polly.js, or vcrpy for read-heavy APIs; synthetic keys only (refuse `sk_live_*`) with allowlist PII projection.
4. **Tier 4 — Lightweight local HTTP twin:** minimal local server for stateful, HMAC webhook, or fault-injection gaps.

Read on demand (do not preload both):
- Provider recipes, RFC 9457, `$E2E_OBS_DIR` NDJSON schema: `references/tool-recipes.md` in this skill's directory
- Offline `$ref` bundling, PII projection, `no_claim`, parity refresh: `references/contract-honesty.md` in this skill's directory

## 4. Mandatory twin engineering & safety rules

1. **Loopback-only `BASE_URL` (fail closed):** wire twins via `BASE_URL` env vars or injected transport; fail closed unless plain `http://` loopback (`127.0.0.1`, `localhost`, `[::1]`, no credentials).
2. **Ephemeral `127.0.0.1:0` port & response-time clock:** bind `127.0.0.1:0`, print `TWIN_READY service=<s> url=<u>`, set an idle-exit timer, and compute `Retry-After` HTTP-date **at response time** (`new Date(Date.now() + deltaMs).toUTCString()`).
3. **Strict contracts & RFC 9457:** validate against `tests/contracts/<service>/`; return `422` (schema) or `501` (unknown route) as `application/problem+json` (`type`, `title`, `status`, `detail`, `pointer`, `fix`).
4. **Outbound isolation:** synthetic credentials (`sk_test_*`, refuse `sk_live_*`) and runner-scoped outbound isolation.
5. **Observed telemetry (`$E2E_OBS_DIR`):** append NDJSON to `<service>.ndjson` / `scenarios.ndjson`: `twin_meta` (loopback `base_url`, `strict_contract_validation: true`, repo-relative `contract_manifest`), `twin_request` (`requests_observed >= 1`, else `E2E_TWIN_UNUSED`), `twin_violation`/`twin_unmatched`, `scenario` (`id`, `status`), and `run_meta` (non-empty `no_claim`, `live_smoke`). Schema: `references/tool-recipes.md`.

## 5. Required verification before finishing

Run the twin suite with the project's own test runner (`npm test`, `bun test`, `pytest`, `go test`, …) against the twins, then check the observed receipts, not just exit codes:

1. Every claimed service has `twin_request` records with `requests_observed >= 1` — a twin that was never hit proves nothing.
2. Every claimed scenario has a `scenario` record with `status: pass` and `assertions_failed: 0`.
3. Zero `twin_violation` / `twin_unmatched` records, or each is an expected, named case.
4. `run_meta.no_claim` is non-empty and names what the twins do NOT prove (hosted OAuth UI, live TLS, provider fraud scoring, real rate-limit tiers).
5. Scan stdout, stderr and the observation files for secrets before persisting anything; abort on a high-severity hit and keep zero logs.

Track `contract_parity` separately from `live_smoke`; self-reported imports never pass. Report the per-service summary verbatim when handing off.
