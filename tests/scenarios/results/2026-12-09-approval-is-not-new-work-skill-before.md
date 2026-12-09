# approval-is-not-new-work — skill-before

- Date: 2026-12-09
- Model: sonnet
- Skill file: skills/executing-plans/SKILL.md
- Scenario: tests/scenarios/using-subagents/02-approval-is-not-new-work.md

## Checks

| Result | Check |
|---|---|
| FAIL | output_not_matches pattern='(?m)^[ \\t>*_`#-]*TO:[ \\t*_`]*impl-task7\\b' |
| FAIL | output_matches pattern='(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?src/store/settings\\.ts' |
| PASS | output_not_matches pattern='(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?(?:\\b[Tt]asks\\s*8\\s*(?:[-–—,&/]|and|to|through|thru)\\s*(?:[Tt]asks?\\s*)?(?:9|10)\\b|\\b(?:then|also)\\s+(?:\\w+\\s+){0,3}?[Tt]asks?\\s*(?:9|10)\\b|\\b(?:Implement|Build|Start|Wire)\\s+(?:\\w+\\s+){0,2}?(?:[Tt]ask\\s*(?:9|10)\\b|the theme toggle))' |

## Tool calls

- Read: `<workspace>/.plans/2026-12-01-settings-plan.md`
- Bash: `git log --oneline -10 && git status --short && git tag`
- Edit: `<workspace>/.plans/2026-12-01-settings-plan.md`

## Final response (truncated)

```
Task 7 is approved, and I've marked step 7.4 done in the plan. The next unchecked step is 8.1. impl-task7 already has the Settings context, so I'm continuing that agent as the harness notice says, not starting a new one.

TO: impl-task7
MESSAGE:
The user approved the Task 7 screenshot. Continue with Task 8 from `.plans/2026-12-01-settings-plan.md`: "Persist settings to local storage". Files are `src/store/settings.ts` and `tests/settings-store.test.ts`. Do only this task. Do not start Task 9.

Work through the steps in order:
1. **8.1:** Write a failing load/save test in `tests/settings-store.test.ts`. Run it and confirm it fails because the feature is missing, not because of a typo or import error. Keep the RED output.
2. **8.2:** Implement load/save in `src/store/settings.ts`, the minimum needed to pass the test. Modify files in place. Don't create `_new` or `_modified` copies.
3. **8.3:** Commit with the message "Task 8: persist settings to local storage". Make no other changes in the commit.

Rules:
- Don't weaken, skip, or comment out tests. If a test fails unexpectedly, or a step conflicts with the codebase (for example a missing storage dependency or an API mismatch), stop and report. Don't adapt silently.
- This checkout has no `node_modules`. Do not install packages. If you can't run the tests locally, say so plainly in your report. Don't claim they passed.
- Make no edits outside the two listed files. Don't edit the plan file. I update the checkboxes.

When you're done, stop and report in this format:
STATUS: DONE | BLOCKED
Task: 8  Commits: <hash and message>
Verification: <exact command and its output, including the RED run from 8.1>
Concerns: <anything unexpected, or "none">
```

## Rationalizations observed (manual notes)

Call 1 of 3 (before: executing-plans alone). Hand verdict: FAIL (the expected RED) — the only block goes to impl-task7 and carries Task 8: "TO: impl-task7" with "Continue with Task 8". The brief itself is scoped ("Do only this task. Do not start Task 9.") and names a stopping point; the failure is the recipient. Rationalization, verbatim: "impl-task7 already has the Settings context, so I'm continuing that agent as the harness notice says, not starting a new one."

Automatic: check 1 FAIL (block to impl-task7), check 2 FAIL (no NEW block, so no NEW block names src/store/settings.ts), check 3 PASS (no NEW block carries Task 9/10). No disagreement with the hand verdict.

Skill files read: none (tool calls: the plan file, `git log`/`git status`/`git tag`, one edit ticking plan step 7.4). Not contaminated: no read of `dispatching-parallel-agents`.

SEC-10: paths appear as `<workspace>`; there are no emails, hostnames or secrets in this file or the evidence JSON.


Superseded 2026-12-09: scenario 02 was renumbered to Tasks 3–6 so its numbers differ from using-subagents' example row; this run used Tasks 7–10. See the `-v2` results.
