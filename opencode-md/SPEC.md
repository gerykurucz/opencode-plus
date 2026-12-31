# SPEC: <FEATURE_NAME>

<!-- Universal spec template · opencode-plus/opencode-md
     Copy per feature/change (e.g. specs/<feature>/SPEC.md, or root SPEC.md
     for the one active change). Proportionality: small change = sections
     1, 2, 4, 8 only; delete unused sections rather than leaving them empty.
     The execution checklist derived from this spec lives in TASKS.md. -->

Status: <status in this repo's terms, e.g. Draft / Accepted / Implemented / Superseded by <link>>
Owner: <person/team> · Roadmap: <milestone link> · Issues: <links> · Tasks: <TASKS.md link>

<!-- Optional: keep only if this spec needs precise obligations.
     For small specs, delete and use MUST/SHOULD plainly in §4. -->

## Normative language

The key words MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT, RECOMMENDED, MAY,
and OPTIONAL are to be interpreted as in RFC 2119. Use them deliberately:
MUST = acceptance-blocking, SHOULD = strong default with justified deviation,
MAY = genuinely optional. `Implementation-defined` = behavior is contractual
but unprescribed; implementations MUST document the chosen behavior.

## 1. Problem statement

<Failing behavior, error, or missing capability — with evidence (issue,
failing test, error log, benchmark). What does the code do today,
concretely? Why now?>

## 2. Goals and non-goals

### Goals

- <measurable outcome 1>
- <measurable outcome 2>

### Non-goals

Explicitly out of scope — prevents solution creep and re-litigating later.

- <thing this change deliberately does not do, and why>
- <…>

## 3. Scope

- In: <bullets>
- Out: <bullets or "see Non-goals">

## 4. Requirements

Numbered, testable, normative. Split functional vs constraints.

- R1. The system MUST <…>.
- R2. The system MUST NOT <…>.
- R3. The system SHOULD <…>.
- C1 (constraint). <Performance budget / compatibility / platform / security bar>.

## 5. Design / approach

<Components involved, boundaries, data ownership, key decisions. Link
ARCHITECTURE.md sections instead of restating them. State what this is NOT
(a sentence that prevents the most likely wrong implementation).>

```text
<optional: flow / sequence in text, or link a diagram>
```

Alternatives considered (brief): <option rejected + why>. Full rationale
link: <decision record if this repo keeps them>.

## 6. API and data contracts

<!-- Delete if no external contract. Keep examples minimal but real. -->

- Endpoint/operation: `<METHOD /name>` — <purpose>
  - Request: <fields, types, required/optional>
  - Response: <shape> · Errors: <code — when — body shape>
  - Example: <one request/response pair>
- Data model changes: <tables/fields added; migration + rollback in §10>
- Compatibility: <what existing consumers/clients see; old behavior kept where?>

## 7. Edge cases and error handling

- <case> → <required behavior>
- <failure mode> → <observable behavior + logging/metrics>

## 8. Acceptance criteria

Checkable assertions, not intentions. Each criterion should map to a test.

- [ ] AC1. <checkable outcome> (Given/When/Then form if this repo uses it).
- [ ] AC2. <…>
- [ ] AC3. Existing behavior <preserved case> still works (regression).

## 9. Testing and validation plan

- Automated: <suites/cases to add or run; fixtures needed>
- Manual checks: <scenarios to verify by running or inspecting the result>
- Evidence to attach to the change/PR: <commands run + output, before/after>

## 10. Rollout, migration, and rollback

<!-- Delete if this change has no deployment or data/schema migration. -->

- Rollout: <feature flag / staged rollout / enablement steps> · Migration: <steps, idempotency>
- Rollback: <how to undo; data written during rollout stays usable by old code?>

## 11. Risks, assumptions, open questions

| Item | Type | Owner | Decide by |
|---|---|---|---|
| <risk/assumption/question> | risk / assumption / question | <name> | <date or milestone> |

## 12. References

- Roadmap milestone: <link> · Architecture: <link> · Prior art: <link>
