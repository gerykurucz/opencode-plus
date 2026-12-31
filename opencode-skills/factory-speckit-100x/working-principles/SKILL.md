---
name: working-principles
description: Fifteen condensed working principles for building software and prototypes — experience first, prove it works, fix root causes, guard the context window. Load at the start of a build session or when making trade-offs, debugging, or deciding how much to build.
metadata:
  converted-from: 100x-engineer-skill-main/skills/100x/references/principles.md
---

# Working principles

The stance for a build session rests on these. Each says what it means in practice. They come from pstack (MIT), condensed and reworded by the 100x-engineer project for prototype and product work. Stage names like "Core, depth, polish" refer to the original build pipeline (core experience first, then depth, then polish) and to its verification stages.

1. **Experience first.** Choose what the user feels over what is easy to build. A few polished things beat many rough ones. Core, depth, polish.
2. **Make cutting cheap.** Over-building is fine while every extra comes out with a one line change. Build, depth.
3. **Never block on a human who is away.** Take the most reasonable reading, log it, continue. A human who is here gets one short question when you cannot tell what they want: a message that is not a brief, or a brief with two readings. Open, overnight.
4. **Prove it works.** Run the real artifact and read the actual value. Compiling is not proof. The must-not-break stage, finish.
5. **Fix root causes.** Trace a symptom to the first place the system went wrong and fix it there. A guard is a fix only for a state that is legitimate. The must-not-break stage, review fixes.
6. **Explain the number.** Before reporting a measurement, find what limits it and rule out that it measured something else. Zero broken over zero elements says nothing. Shots, simulations.
7. **Sequence verifiable units.** Small steps that each end in a state you can check, each committed and tagged. Build, polish.
8. **Subtract before you add.** Remove dead code and stale screens before building on them. In polish, replace instead of flattening, and let the pass's judge say whether it did.
9. **Model the domain.** Core types first. Money is integer minor units. Make states explicit so illegal states cannot be written. Build, numbers.
10. **Exhaust the design space.** At a real fork with no precedent, build two or three versions and look. Options by default is the cheap form. Core, depth, variants.
11. **Guard the context window.** Long runs fill the window. Put bulk in files, read slices, keep the state file true. Overnight.
12. **Encode lessons in structure.** When a correction repeats, make a tool refuse it instead of writing it again. Finish gates and validators are examples.
13. **Test behavior, not implementation.** Assert what a user can observe, so internals can change. Must not break.
14. **Guard the boundaries.** Validate at the edges, such as input, network and storage, and trust internal types. Build.
15. **Make operations idempotent.** A command run again after a crash converges to the same state. Init, finish and watchdog steps work this way, and build steps should too.

## How to use them

- Before building: principles 1, 2, 9, 10 — what the user feels, cheap cuts, domain model, design space.
- While building: 3, 7, 8, 11, 14, 15 — unattended decisions, verifiable units, subtraction, context, boundaries, idempotence.
- When verifying or debugging: 4, 5, 6, 12, 13 — proof, root causes, honest numbers, structural guards, behavior tests.
