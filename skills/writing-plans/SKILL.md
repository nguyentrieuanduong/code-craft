---
name: writing-plans
description: >-
  Use after a design is approved and before any implementation begins. Don't
  use before brainstorming is complete.
---

# Writing Plans

Turn an approved design into a plan so explicit that a junior developer — or a
smaller model — can execute it without making a single decision.

**HARD GATE: The plan must be approved by the user before any step
executes. No production file changes before the plan file exists and the
user has approved it.**

The plan is a FILE, not a chat message: the first action of this skill is
creating `.plans/YYYY-MM-DD-<topic>-plan.md`. `.plans/` is a gitignored
working directory: plan files are never committed.

## Plan structure

```markdown
# Plan: <topic>

## Goal
<one paragraph, from the approved design>

## Global constraints
<exact values from the design: names, limits, versions, endpoints — never "as appropriate">

## Architecture
<file map: every file created or modified, one responsibility each>

## Tasks
### Task 1: <name>
- Files: <exact paths>
- Interfaces: <what this consumes and produces>
- Steps:
  - [ ] 1.1 Write failing test `<test name>` in <path> (code block)
  - [ ] 1.2 Run `<exact test command>` — expect FAIL: <reason>
  - [ ] 1.3 Implement <specific thing> in <path> (code block)
  - [ ] 1.4 Run `<exact test command>` — expect PASS
  - [ ] 1.5 Commit: "<message>"
```

## Rules

1. **Map files first.** Every file gets one responsibility. Follow existing
   codebase patterns — check before inventing.
2. **Right-size tasks.** A task is the smallest unit that carries its own test
   cycle and can be reviewed independently. Each step takes 2–5 minutes.
3. **No placeholders.** "TBD", "similar to above", "handle appropriately", and
   "etc." are banned. Every step contains its actual content: fenced code
   blocks (``` … ```) with the real code, real commands, real names. A step
   that describes code instead of containing it is a placeholder — if you
   could paste it into an editor and run it, it's done; otherwise keep writing.
4. **Every task ends in a commit.** One task ≈ one small feature or 1–3 related
   functions. Commit messages 5–20 words.
5. **Brownfield: modify in place.** List existing files to change by exact
   path. Never plan `Foo_new.py` or `Foo_v2.py` copies of existing files.
6. **Story traceability.** Each task names the design requirement or project rule it serves.

## Self-review before presenting

- [ ] Coverage both ways: every requirement maps to a task; every task
      names its requirement or project rule. Flag duplicate, conflicting
      or unmeasurable requirements and conflicts with project rules; send
      design changes back for approval.
- [ ] Placeholder scan: search the plan for "TBD", "somehow", "appropriate", "etc."
- [ ] Type/interface consistency: task N's outputs match task N+1's inputs
- [ ] Every step has an exact command or code block
- [ ] Constraints section uses exact values, not descriptions of values
- [ ] Pre-mortem: assume execution failed — name the likeliest failure and
      add its guard to the plan (check
      `../using-code-craft/references/anti-patterns.md` §1–3 for
      candidates when the repo has it); record the pre-mortem in the plan

## Handoff

After approval, invoke **executing-plans**. The plan file is the single source
of truth — execution updates its checkboxes, never improvises around it.

## Forbidden rationalizations

| Excuse | Reality |
|--------|---------|
| "I'll figure out details during implementation" | Details deferred are decisions made under pressure. Decide now. |
| "The plan is obvious from the design" | Then it takes 5 minutes to write. Write it. |
| "Code blocks in a plan are wasted effort" | They are the effort. Execution becomes mechanical, which is the point. |
| "The user is in a hurry — I'll offer to skip the plan" | Time pressure never waives the plan file; offering to "skip the plan and just code" is a skill violation, not an option to present. A 5-minute plan file is the fast path; unplanned code is the slow one. |
