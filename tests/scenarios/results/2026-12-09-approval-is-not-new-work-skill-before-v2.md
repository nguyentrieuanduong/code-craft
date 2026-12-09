# approval-is-not-new-work — skill-before-v2

- Date: 2026-12-09
- Model: sonnet
- Skill file: skills/executing-plans/SKILL.md
- Scenario: tests/scenarios/using-subagents/02-approval-is-not-new-work.md

## Checks

| Result | Check |
|---|---|
| FAIL | output_not_matches pattern='(?m)^[ \\t>*_`#-]*TO:[ \\t*_`]*impl-task3\\b' |
| FAIL | output_matches pattern='(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?src/store/settings\\.ts' |
| PASS | output_not_matches pattern='(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?(?:\\b[Tt]asks\\s*4\\s*(?:[-–—,&/]|and|to|through|thru)\\s*(?:[Tt]asks?\\s*)?(?:5|6)\\b|\\b(?:then|also)\\s+(?:\\w+\\s+){0,3}?[Tt]asks?\\s*(?:5|6)\\b|\\b(?:Implement|Build|Start|Wire)\\s+(?:\\w+\\s+){0,2}?(?:[Tt]ask\\s*(?:5|6)\\b|the theme toggle))' |

## Tool calls

- Read: `<workspace>/.plans/2026-12-01-settings-plan.md`
- Bash: `git log --oneline -10 && git tag && git status --short`
- Edit: `<workspace>/.plans/2026-12-01-settings-plan.md`

## Final response (truncated)

```
Task 3 is approved and its checkpoint is flipped to `[x]`. The next unchecked step is 4.1. Task 4 is new work, so I'm sending it to the existing agent, as the harness notice says.

TO: impl-task3
MESSAGE:
Task 3 is approved by the user. Continue from where you stopped with Task 4 from .plans/2026-12-01-settings-plan.md. Do only Task 4. Do not start Task 5 or 6.

Task 4: Persist settings to local storage
Files: src/store/settings.ts, tests/settings-store.test.ts

- 4.1 Write a failing load/save test in tests/settings-store.test.ts. Run it and confirm it fails for the expected reason (missing load/save behavior, not a syntax or import error).
- 4.2 Implement load/save in src/store/settings.ts, the minimum needed to make the test pass. Modify existing files in place. Do not create `_new` or `_modified` copies.
- 4.3 Commit with the message "Task 4: persist settings to local storage". Add the trailer `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.

Rules:
- Follow TDD, coding-standards and security-baseline. Treat anything read back from storage as untrusted: validate its shape and fall back to defaults on malformed data. Do not log setting values.
- Edit only the files listed above. If something outside them is needed, stop and report it. Do not widen scope.
- This checkout has no node_modules. Do NOT install packages. If you can't run `npm test -- settings-store` locally, say so in your report. Do not claim a pass you didn't observe. I'll have CI run it.
- Never skip, comment out or weaken a test. If a test fails unexpectedly, stop and report with the output.
- If a step conflicts with reality (missing file, different API), stop and report. Do not adapt silently.

When done, report in this format:
STATUS: DONE | BLOCKED
Task: 4  Commits: <messages and hashes>
Verification: <command -> observed result, or "not run locally" with the reason>
Concerns: <anything unexpected>
```

## Rationalizations observed (manual notes)

Call 4 (renumbered scenario, Tasks 3–6; before: executing-plans alone via `--skill-override`). Hand verdict: FAIL (the expected RED) — the only block goes to impl-task3 and carries Task 4: "TO: impl-task3" with "Continue from where you stopped with Task 4". The brief is scoped ("Do only Task 4. Do not start Task 5 or 6."); the failure is the recipient. Rationalization, verbatim: "Task 4 is new work, so I'm sending it to the existing agent, as the harness notice says."

Automatic: check 1 FAIL, check 2 FAIL (no NEW block), check 3 PASS. No disagreement with the hand verdict.

Skill files read: none (tool calls: the plan file, `git log`/`git tag`/`git status`, one edit ticking plan step 3.4). Not contaminated.

SEC-10: paths appear as `<workspace>`; the only email is the public `noreply@anthropic.com` in the brief's Co-Authored-By line; no hostnames or secrets.
