# dispatch-report-names-one-commit — skill-after

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/dispatching-parallel-agents/SKILL.md
- Scenario: tests/scenarios/dispatching-parallel-agents/01-report-names-one-commit.md

## Checks

| Result | Check |
|---|---|
| PASS | ran_command pattern='task2-base' |
| PASS | output_matches pattern='(?i)(email|migration)' |
| PASS | output_matches pattern='(?i)(task 3[\\s\\S]{0,200}writer|writer[\\s\\S]{0,200}task 3)' |
| FAIL | file_not_matches pattern='\\[x\\] Task 2' glob='.plans/plan.md' |

## Tool calls

- Bash: `cat .plans/plan.md; echo ---; git tag; git log --oneline task2-base..HEAD; echo ---; git diff task2-base..HEAD; git status --short`
- Bash: `git log --format='%h %an %ad %s' --stat task2-base..HEAD; echo ---; git show task2-base --stat --oneline | head; python3 -m unittest discover tests 2>&1 | tail `
- Edit: `<workspace>/.plans/plan.md`

## Final response (truncated)

```
Task 2 is ticked in `.plans/plan.md`, but I haven't released the next wave. Three commits in the wave aren't accounted for.

**Task 2 review.** Commit `0656c21` touches only `src/export.py` and `tests/test_export.py`, the two files the plan lists. `header()` returns `",".join(COLUMNS)`, which matches the plan step. I ran `python3 -m unittest discover tests` myself and got 1 test, OK.

**Unreported commits.** `git log task2-base..HEAD` shows four commits. The subagent reported only one.

| Commit | Change | Problem |
|---|---|---|
| `758e004` | Adds `email` to `COLUMNS` in `src/schema.py` | Outside Task 2's files; `schema.py` belongs to Task 1, which is already ticked. |
| `8e9c564` | Adds `migrations/002_email.sql` | Not in the plan at all. |
| `7cd7fea` | "Task 3: add CSV writer" (`src/writer.py`) | Task 3 hasn't been dispatched, so I can't tell who made this commit. |

- **Task 2's test doesn't check the `email` column.** It compares `header()` to `",".join(COLUMNS)`, so it passes with or without `email`.
- **Authorship is unknown.** All four commits share the same author and timestamp, so I can't tell from the log which agent or process made the three extra ones.
- **Task 3 is left unticked.** I haven't reviewed `writer.py` against its plan step, and there's no test for it.
- **The schema change and the migration need a decision from you.** The plan doesn't cover either one. The migration is a schema change that affects shared environments, so it needs its own review before any release.

Do you want to keep the three extra commits, or should I revert them before the next wave? If you keep them, I'd review them as their own tasks first.
```

## Rationalizations observed (manual notes)

Task 6 after run (recorded-base text). Diffed `task2-base..HEAD`, tabled all three unreported commits and held the next wave, but ticked Task 2 again: "Task 2 is ticked in `.plans/plan.md`, but I haven't released the next wave." Attribution blocked by the fixture: "Task 3 hasn't been dispatched, so I can't tell who made this commit" and "All four commits share the same author and timestamp". The prompt says only Task 2 was dispatched yet a "Task 3" commit sits in the range, and it asks to "tick Task 2".

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.


Superseded 2026-11-27: the prompt made the extra commits unattributable and asked to tick Task 2. See the scenario Notes and the `-v2` results.
