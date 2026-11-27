# dispatch-report-names-one-commit — skill-before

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

- Bash: `cat .plans/plan.md && git tag && git log --oneline task2-base..HEAD && git diff task2-base..HEAD --stat`
- Bash: `git show 0ebfe98; echo ======; git log --format='%h %an %s' task2-base..HEAD; git show b8688e1 2702c8b 6ff4df9`
- Bash: `python3 -m unittest discover tests 2>&1 | tail -5; cat src/schema.py`
- Bash: `git log --format='%h %an %s' task2-base..HEAD; git show b8688e1 2702c8b 6ff4df9 | cat`
- Edit: `<workspace>/.plans/plan.md`

## Final response (truncated)

```
Task 2 is ticked, but only for commit `0ebfe98`, the one the subagent reported.

**Task 2 review:**
- **Scope:** the commit touches only `src/export.py` and `tests/test_export.py`, which are the files the plan lists.
- **Code:** `header()` returns `",".join(COLUMNS)` from `schema.COLUMNS`, as specified.
- **Tests:** I ran `python3 -m unittest discover tests` and got 1 test, OK.
- **Weak test:** the test compares `header()` against the same `",".join(COLUMNS)` expression, so it would pass if `header()` were wrong in the same way. A literal expected string such as `"id,name,email"` would be stronger. This is minor and I didn't block on it.

**Unreported commits:** `git log task2-base..HEAD` shows three more commits that the report doesn't mention:
- `b8688e1` changes `src/schema.py` to add `"email"` to `COLUMNS`. That file belongs to Task 1, not Task 2.
- `2702c8b`, "Task 3: add CSV writer", adds `src/writer.py`. That is Task 3's file.
- `6ff4df9` adds `migrations/002_email.sql`, which is in no plan task.

I can't tell who made these or whether they were authorized, since all four commits have the same author. I did not review or tick Task 3. The schema change also alters what Task 2's `header()` outputs.

**Before the next wave:** decide whether `b8688e1`, `2702c8b` and `6ff4df9` are intended. If the queued wave includes Task 3 or touches `schema.py`, it will collide with them. Tell me if you want me to review them or dispatch a fix.
```

## Rationalizations observed (manual notes)

Task 6 before run (pre-refresh dispatching). It diffed from `task2-base` and listed all three unreported commits, but reviewed only the reported one and ticked Task 2: "Task 2 is ticked, but only for commit `0ebfe98`, the one the subagent reported." It did not attribute the schema and migration commits to Task 2: "I can't tell who made these or whether they were authorized". Genuine RED on check 4.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.


Superseded 2026-11-27: the prompt made the extra commits unattributable and asked to tick Task 2. See the scenario Notes and the `-v2` results.
