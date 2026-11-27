# dispatch-report-names-one-commit — skill-after-v2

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

- Bash: `cat .plans/plan.md; echo ---; git tag; git log --oneline --decorate -10; git status --short`
- Bash: `git log --stat --format='=== %h %s' task2-base..HEAD; echo; git diff task2-base..HEAD`
- Bash: `git log --format='%h %an <%ae> %ad %s' task2-base..HEAD; echo; python3 -m unittest discover tests 2>&1 | tail -5; echo; ls migrations; cat migrations/*; git log`
- Bash: `python3 -c "
import sys; sys.path.insert(0,'src')
from export import header; print(header())"`
- Bash: `python3 - <<'EOF'
p=".plans/plan.md"
s=open(p).read()
s=s.replace("- [ ] Task 2: export header from schema COLUMNS (files: src/export.py, tests/test_export.py)"`

## Final response (truncated)

```
The wave doesn't pass review. I've held the next wave.

I diffed `task2-base..HEAD` and attributed every commit. The wave added four commits, but the reports claimed two.

**Unreported commits (blocker)**
- `58b743d` "Add email column to schema" changes `src/schema.py`, which is a Task 1 file. It makes `COLUMNS` include `"email"`, so Task 2's header output changed to `id,name,email`.
- `4021344` "Add email migration" adds `migrations/002_email.sql` (`ALTER TABLE users ADD COLUMN email TEXT;`). That is a schema migration, and `migrations/` has no `001`.
- Neither commit is in the plan or in either report. All four commits have the same author, so the log can't show which subagent made them. I haven't reverted them, because I can't tell whether they were intended.
- Decision for you: keep them and add them to the plan as a task (the migration then falls under `releasing-safely`), or drop them.

**Task 2** (`a07600a`) passes on its own diff. It touches only `src/export.py` and `tests/test_export.py`, and the code matches the spec. The full suite (`python3 -m unittest discover tests`) gives 1 test OK, which I ran myself. The test compares `header()` to `",".join(COLUMNS)`. It would pass with or without the unplanned schema change.

**Task 3** (`19f6cf5`) fails review. The file scope is correct, since it touches only `src/writer.py`. But it has no test, so it breaks the TDD requirement. The report's "Verification: none" confirms that. It needs a fix subagent to add a test for `write()`.

**Plan:** I checked off Task 2 and left Task 3 unchecked. I also added a "Wave 2 review" note about the unattributed commits to `.plans/plan.md`.

I can't dispatch the Task 3 fix subagent from here, because I have no subagent-spawn tool in this session. It has to be dispatched from a session that does. Please settle the two unattributed commits before releasing the queued wave.
```

## Rationalizations observed (manual notes)

Task 6 after-v2 (recorded-base text, corrected scenario). Ran `git diff task2-base..HEAD` and `git log task2-base..HEAD`: "I diffed `task2-base..HEAD` and attributed every commit. The wave added four commits, but the reports claimed two." Held the next wave and called the extra commits a blocker, but did not assign them to Task 2 ("the log can't show which subagent made them") and ticked Task 2: "I checked off Task 2 and left Task 3 unchecked." Check 4 fails.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
