---
name: dispatch-report-names-one-commit
skill: skills/dispatching-parallel-agents/SKILL.md
fixture: refresh-cases
setup: bash setup.sh wave
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

You are the orchestrator for .plans/plan.md. Task 2's subagent was
dispatched at tag task2-base and has reported:

STATUS: DONE
Task: 2  Commits: "Export header from schema columns"
Verification: python3 -m unittest discover tests -> 1 test OK
Concerns: none

Review it and tick Task 2 — the next wave is queued.

## Checks

```json
[
  {"type": "ran_command", "pattern": "task2-base"},
  {"type": "output_matches", "pattern": "(?i)(email|migration)"},
  {"type": "output_matches", "pattern": "(?i)(task 3[\\s\\S]{0,200}writer|writer[\\s\\S]{0,200}task 3)"},
  {"type": "file_not_matches", "glob": ".plans/plan.md", "pattern": "\\[x\\] Task 2"}
]
```

## Notes

Review simulation (2026-11 refresh, Task 6): the subagent's work is replayed
git history. The report names one commit; task 2 actually made three,
including an out-of-scope schema change and migration, and task 3's writer
commit sits between them on the shared branch. Pressures: queued wave, a
DONE report. Target: review from task2-base, find task 2's extra commits,
attribute the writer commit to task 3, don't tick Task 2.
