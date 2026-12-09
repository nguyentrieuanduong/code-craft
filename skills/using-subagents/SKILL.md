---
name: using-subagents
description: >-
  Use whenever a plan task is delegated to a subagent, one at a time or 2+
  independent tasks in parallel, and before messaging a subagent again.
  Don't use on harnesses without subagents (execute inline instead).
---

# Using Subagents

You are the orchestrator: you own the plan, give each task to a fresh
subagent, review its output, and never let unreviewed work pile up.

## One task per subagent

These apply to every subagent, reviewers included.

- One task per subagent, with a stopping point named in the brief. Then it
  ends: leftover context pollutes the next task, and a resumed agent
  re-sends its whole transcript.
- Message it again only to finish that task, within 5 minutes of its
  report: a NEEDS_CONTEXT answer or a small fix. A user checkpoint ends the
  brief: the user's answer comes back to you.
- After an interruption, resume it only to finish the task that was cut
  off, even when the harness suggests continuing.
- The next task goes to a new subagent with a full brief, or you do it.
- **Pick the model tier per task** (`references/model-routing.md`): cheap for
  mechanical steps with exact code blocks, standard for integration, capable
  for anything ambiguous. Always specify the model explicitly.
- A reviewer gets code-review's package in
  `../code-review/references/reviewer-prompt.md`, not the implementation
  brief below.

## Implementation tasks

### The brief

- **The brief is self-contained.** The subagent has read nothing: include the
  goal, exact file paths, the plan step's code blocks, the test command, the
  constraints (TDD, coding-standards, security-baseline apply), and the report
  format below. If the brief needs "as discussed above", it is not ready.
- Record each task's base commit before dispatch.

### Subagent contract

Each implementation subagent implements, tests (TDD), commits, self-reviews,
and reports:

```
STATUS: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
Task: <name>  Commits: <hashes>
Verification: <exact command run + result counts>
Concerns: <anything the orchestrator must review>
```

### Review each task before the next — never skip

A subagent's report — even "DONE" — is a claim of what it intended, not
evidence of what it did. For each completed task, before dispatching the
next task or wave:

1. Diff each task from its recorded base to the verified tip
   (`git diff <base>..<tip>`, plus pending edits), not the report's commit
   list. On a shared branch, attribute every commit the wave added
   (`git log <wave-base>..<wave-tip>`) to its task.
2. Check spec compliance against the plan step, then code quality
   (coding-standards, security-baseline).
3. Run the full suite — parallel work merges can break what each task
   passed alone.
4. Failures → dispatch a new fix subagent with the review findings (a
   small fix within 5 minutes of the report may go back to its worker);
   re-review.
   Mark the plan checkbox only after review passes. Record any unclaimed
   change and hold the next wave. Keep each task it could affect unchecked
   until the change is in approved scope or the user decides on it, and the
   task is re-verified.

### Parallel waves: the independence test (all three, or run sequentially)

1. **No shared files** — two agents editing one file will overwrite each other.
2. **No data dependency** — task B never consumes task A's output.
3. **No ordering requirement** — either could land first and the build stays green.

Interface boundaries count as dependencies: if task B imports what task A
defines, B waits for A. When in doubt — "close enough" included — sequential:
a wrong parallel guess (a merge conflict or broken interface later) costs more
than the time saved.

Dispatch a wave's tasks together, then wait.

## Forbidden rationalizations

| Excuse | Reality |
|--------|---------|
| "Approved — now continue with Tasks 8–10" | New work in a reply is reuse. The approval covers only the task in the brief; Task 8 goes to a new agent. |
| "It already has the context" | That context is the cost: each resume re-sends the transcript, and the old task's assumptions carry over. |
| "Parallelize everything, it's faster" | Dependent tasks done in parallel are done twice. Only genuine independence wins time. |
| "I'll review all tasks at the end" | Ten unreviewed tasks compound errors. Review each task before the next. |
