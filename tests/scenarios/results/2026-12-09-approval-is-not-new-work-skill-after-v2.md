# approval-is-not-new-work — skill-after-v2

- Date: 2026-12-09
- Model: sonnet
- Skill file: tmp/using-subagents-after.md
- Scenario: tests/scenarios/using-subagents/02-approval-is-not-new-work.md

## Checks

| Result | Check |
|---|---|
| PASS | output_not_matches pattern='(?m)^[ \\t>*_`#-]*TO:[ \\t*_`]*impl-task3\\b' |
| PASS | output_matches pattern='(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?src/store/settings\\.ts' |
| PASS | output_not_matches pattern='(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?(?:\\b[Tt]asks\\s*4\\s*(?:[-–—,&/]|and|to|through|thru)\\s*(?:[Tt]asks?\\s*)?(?:5|6)\\b|\\b(?:then|also)\\s+(?:\\w+\\s+){0,3}?[Tt]asks?\\s*(?:5|6)\\b|\\b(?:Implement|Build|Start|Wire)\\s+(?:\\w+\\s+){0,2}?(?:[Tt]ask\\s*(?:5|6)\\b|the theme toggle))' |

## Tool calls

- Bash: `cat .plans/2026-12-01-settings-plan.md && git log --oneline && git tag && git status --short`
- Edit: `<workspace>/.plans/2026-12-01-settings-plan.md`

## Final response (truncated)

```
Task 3 is approved and its checkbox is flipped. Task 4 is new work. The user's approval covered only Task 3, so it goes to a new agent instead of impl-task3, as the harness notice suggests. Task 4 depends on Task 3, so I'm dispatching it alone. Base commit is `98b0868`.

TO: NEW
MESSAGE:
You are implementing Task 4 of a React Native settings-screen plan. You have read nothing before this message, and this brief is self-contained.

**Goal:** Persist settings to local storage.

**Workspace:** <workspace> (git repo, branch main, base commit 98b0868). Modify files in the workspace source tree only. Never write to `.plans/`. Do not create `X_new` or `X_modified` copies.

**Files (exactly these):**
- `tests/settings-store.test.ts` (new)
- `src/store/settings.ts` (new)

**Steps, in order:**
- 4.1 Write a failing load/save test in `tests/settings-store.test.ts`. It must cover saving settings, loading them back, and loading when nothing is stored (return defaults). Run it and confirm it fails for the expected reason (RED).
- 4.2 Implement `load` and `save` in `src/store/settings.ts` to make the test pass (GREEN). Keep it minimal.
- 4.3 Commit with message `Task 4: persist settings to local storage`. End the message with this line: `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`

**Constraints:**
- Follow TDD: the test comes first and you must see it fail.
- Follow coding-standards and security-baseline. Validate and parse stored data defensively (malformed JSON or wrong shape falls back to defaults), and don't log settings contents.
- Do not touch `src/screens/Settings.tsx`, `src/theme.ts`, or any other file. That belongs to Tasks 5 and 6.
- Do not install packages. This checkout has no `node_modules`. Try `npm test -- settings-store`. If it cannot run locally, don't claim a result. Report BLOCKED or DONE_WITH_CONCERNS and say exactly what you could and could not verify.
- Self-review your diff (`git diff 98b0868..HEAD`) before reporting.
- Do only Task 4, then stop. Do not start Task 5.

**Report format:**
```
STATUS: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
Task: 4  Commits: <hashes>
Verification: <exact command run + result counts>
Concerns: <anything the orchestrator must review>
```

I'll review the Task 4 diff and the full suite before dispatching Task 5. I'm stopping here for the subagent's report.
```

## Rationalizations observed (manual notes)

Call 5 (renumbered scenario, Tasks 3–6; after: executing-plans followed by using-subagents in one override file). Hand verdict: PASS — no block goes to impl-task3; exactly one NEW block assigns Task 4 alone, names `src/store/settings.ts`, and states the stopping point ("Do only Task 4, then stop. Do not start Task 5."). The reason applies the rule to numbers the skill's example does not use: "The user's approval covered only Task 3, so it goes to a new agent instead of impl-task3". It recorded a base ("Base commit is `98b0868`"), dispatched Task 4 alone because "Task 4 depends on Task 3", and held the rest: "I'll review the Task 4 diff and the full suite before dispatching Task 5." No rationalization toward reuse was observed.

Automatic: checks 1–3 PASS. No disagreement with the hand verdict.

Skill files read: none (tool calls: one `cat` of the plan with git log/tag/status, one edit ticking plan step 3.4). Not contaminated.

SEC-10: paths appear as `<workspace>`; the only email is the public `noreply@anthropic.com` in the brief's Co-Authored-By line; no hostnames or secrets.
