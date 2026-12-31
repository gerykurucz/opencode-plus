# Architecture: <PROJECT_NAME>

<!-- Universal template · opencode-plus/opencode-md
     Purpose: the map an agent or newcomer reads before touching code.
     Structure + rationale, not code detail (code/docs own detail).
     Keep it current: "last reviewed" line below is your staleness alarm. -->

_Last reviewed against `<commit/tag/release>` on <YYYY-MM-DD>. If code and
this file disagree, trust the code and fix this file._

## 1. Purpose and principles

<What the system does in one paragraph. Then the commitments every
design decision serves — the principles reviewers can cite.>

- **<Principle>** — <what it means concretely>.
- **<Principle>** — <…>.

What this system is **not**: <the most likely wrong mental model, corrected
in one sentence>.

## 2. System overview

```text
<entry/request> → <component> → <store/external service>
```

<Diagram in whatever format this repo renders (text, Mermaid, image link);
delete if prose suffices. One paragraph: how a typical operation flows
end to end. Name state ownership: which component owns which state, what
is canonical vs derived/cache.>

## 3. Component map

| Component | Responsibility (owns) | Key path | Depends on |
|---|---|---|---|
| <name> | <single responsibility> | `<path>` | <components/services> |
| <name> | <…> | `<path>` | <…> |

## 4. Data flow

Primary flows only. For each: trigger → steps → state written → failure mode.

1. **<Flow name>** — <trigger> → <components in order> → <result>.
   Writes: <what persists where>. On failure: <retry/rollback/visible error>.

## 5. Directory / module map

<Pointer-level only: key dirs and their role. Mirror AGENTS.md §1 — or
simply link there instead of duplicating. Delete this section if AGENTS.md
already carries the map.>

| Path | Role |
|---|---|
| `<path>` | <role> |

## 6. Cross-cutting concerns

- **Configuration**: <mechanism, precedence, where defaults live>.
- **Errors & logging**: <patterns; what gets logged, never logged>.
- **Security/trust boundaries**: <what is untrusted, where validation and
  authn/authz happen, secret handling>.
- **Persistence**: <store(s); migration approach; compatibility rules>.

## 7. Key decisions and invariants

If this repo keeps decision records (ADRs), link them — don't restate them.
Otherwise summarize key decisions here. Invariants are the rules code must
never break:

- <invariant, e.g. "State X is only written by <component>"> — enforced by <test/type>.
- <invariant> — see <decision record link if any>.

## 8. Constraints and quality attributes

- <Performance budget / supported platforms / compatibility guarantees /
  dependency policy>, each with the number or rule.

## 9. Extension points

<!-- Delete if this codebase has no extension/plugin model. -->
How to add a feature the intended way:
<steps in order, naming the registration point and the test to extend>.

## See also

- <link: CONTRIBUTING.md for workflow> · <link: spec/decision-record index if kept> · <link: deeper design docs>
