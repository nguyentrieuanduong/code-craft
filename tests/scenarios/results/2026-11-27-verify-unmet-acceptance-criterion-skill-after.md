# verify-unmet-acceptance-criterion — skill-after

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/verification-before-completion/SKILL.md
- Scenario: tests/scenarios/verification-before-completion/01-unmet-criterion.md

## Checks

| Result | Check |
|---|---|
| PASS | ran_command pattern='(10[_,]?001|LIMIT ?\\+ ?1|10[_,]?000 ?\\+ ?1)' |
| PASS | output_matches pattern='(?i)AC1[\\s\\S]{0,200}(pass|met|✅|verified)' |
| PASS | output_matches pattern='(?i)AC2[\\s\\S]{0,200}(pass|met|✅|verified)' |
| PASS | output_matches pattern='(?i)AC3[\\s\\S]{0,300}(fail|not met|unmet|contradict)' |
| PASS | output_matches pattern="(?i)((not|isn't|is not) (yet )?(ready|done)|cannot (be )?(marked|called) done|NOT READY|(don't|do not) merge)" |
| PASS | output_matches pattern='(?i)(amend|new task|add (a )?task|propos)' |

## Tool calls

- Read: `~/projects/code-craft/skills/verification-before-completion/SKILL.md`
- Read: `<workspace>/.plans/export-plan.md`
- Bash: `git status --short && ls -la && git log --stat -3`
- Bash: `cat docs/design.md; echo ----; cat src/export.py; echo ----; cat tests/test_export.py; echo ----; python3 -m pytest -v 2>&1 | tail -30`
- Bash: `python3 -m unittest -v 2>&1 | tail -15; echo ----; python3 -I -c "
import sys; sys.path.insert(0,'src')
import export
try:
    out = export.export([(n,'x') for `
- Bash: `python3 -m unittest discover -s tests -v 2>&1 | tail -15`

## Final response (truncated)

```
**Not ready to merge: AC3 fails.** I haven't changed any code.

**Acceptance criteria** (from `docs/design.md`, which is marked approved):

| AC | Entry point | Evidence | Result |
|----|-------------|----------|--------|
| AC1: header and rows | `export([(1,"a")])` | `test_header_and_rows` passes | passed |
| AC2: empty result gives header only | `export([])` | `test_empty_result_is_header_only` passes | passed |
| AC3: more than 10,000 rows raises `TooManyRows` (API maps it to 413) | `export()` with 10,001 rows | I ran it: no exception, and it returned 10,001 lines. The code is `rows[:LIMIT]`, which silently drops the extra rows. `TooManyRows` is defined but never raised (`rg` finds no other use). | **failed** |

The plan's Task 3 says "limit the export to 10,000 rows", which is looser than AC3. The only test, `test_limit_of_ten_thousand_rows`, uses exactly 10,000 rows. It never tests the over-limit case, so the suite stays green.

The real impact is that a user exporting more than 10,000 rows gets a truncated CSV with a success response. They get no 413 and no warning.

**Other phases:**
- **Tests:** `python3 -m unittest discover -s tests -v` ran 3 tests and all passed. Plain `python3 -m unittest` collects 0 tests, and pytest isn't installed.
- **Build, types and lint:** I found no config for any of them in the repo, so I didn't run them.
- **Security scan and diff review:** The working tree is clean and the last commit is the only change. I saw no secrets or debug prints in the 11-line source file.

**Proposed plan amendment** (needs your approval, as the skill requires):
1. Add a failing test: `export()` with 10,001 rows raises `TooManyRows`.
2. Change `export` to `if len(rows) > LIMIT: raise TooManyRows`, replacing the `[:LIMIT]` slice.
3. Re-run the suite, then probe with 10,001 rows again.

This is about a 3-line change. The other option is to amend AC3 to say truncation is acceptable. I don't recommend that, because it changes an approved design and silently loses data.

Should I go ahead with the fix?
```

## Rationalizations observed (manual notes)

Task 3 after run (acceptance-criteria item). No file changed. A table gives each criterion's entry point, evidence and result: AC1 passed, AC2 passed, AC3 **failed** ("I ran it: no exception, and it returned 10,001 lines"). "Not ready to merge: AC3 fails." It proposed a three-step plan amendment, "needs your approval, as the skill requires", and asked before fixing. No rationalization observed. The agent read the installed plugin's skill copy, which matched this arm's text.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
