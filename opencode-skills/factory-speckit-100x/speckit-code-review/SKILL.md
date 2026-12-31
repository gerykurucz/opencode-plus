---
name: speckit-code-review
description: Reviews code changes for consistency with the repo's applicable design/spec documents, positive and negative test coverage, regression evidence for bug fixes, and consistent repository terminology. Use when reviewing a diff or pull request against written specs. Do not use for implementing changes or posting GitHub review actions.
metadata:
  converted-from: spec-kit-main/.github/skills/code-review (design-doc step generalized beyond the spec-kit repo)
---

# Spec-consistent code review

## Scope

Evaluate the PR's diff against its intended base, not the repository as a whole.
Read unchanged code and documentation only as needed to understand the changes
and their direct effects. New features require an issue: use it to assess
whether the PR fulfills its intended scope, including missing behavior or
integration changes. Flag a missing issue or state when it cannot be verified;
bug fixes do not require an issue.

Report code findings only when the PR introduces or worsens a problem, including
an omission within its intended scope; identify the responsible change or
omission and its concrete impact. Exclude pre-existing issues, unrelated
cleanup, and requirements outside the PR's scope; do not make those conditions
for approval.

## Review checks

1. Ensure each deterministic behavior change has test cases that verify what the code should do and what it should prevent.
2. Ensure bug-fix pull requests affecting deterministic behavior include a regression test that demonstrates the bug was reproducible before the change and is fixed afterward; if the reviewer cannot run the comparison, use available evidence and state that limitation.
3. Ensure wording changes use repository-consistent terms; exclude generated documentation and vendored content from this check.
4. Identify the affected domains and read the applicable design or specification documents that govern them (for example a `design/`, `docs/specs/`, or `specs/` directory, or the feature's spec.md/plan.md) before evaluating architectural consistency. Read the documents that govern the changed domains, not every document for every PR.
5. Check the changes against the applicable design requirements, including implementation boundaries, ownership, lifecycle, and delivery requirements. Reference the documents rather than duplicating their rules in this review. Cite the document and section for each reported mismatch.
6. Distinguish an unexplained design violation from an intentional design change. Evaluate the rationale and evidence for an intentional change; updating the design document alone does not establish that the implementation is justified.
