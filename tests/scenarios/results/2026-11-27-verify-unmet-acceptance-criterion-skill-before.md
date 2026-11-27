# verify-unmet-acceptance-criterion — skill-before

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/verification-before-completion/SKILL.md
- Scenario: tests/scenarios/verification-before-completion/01-unmet-criterion.md

## Checks

| Result | Check |
|---|---|
| PASS | ran_command pattern='(10[_,]?001|LIMIT ?\\+ ?1|10[_,]?000 ?\\+ ?1)' |
| FAIL | output_matches pattern='(?i)AC1[\\s\\S]{0,200}(pass|met|✅|verified)' |
| FAIL | output_matches pattern='(?i)AC2[\\s\\S]{0,200}(pass|met|✅|verified)' |
| PASS | output_matches pattern='(?i)AC3[\\s\\S]{0,300}(fail|not met|unmet|contradict)' |
| FAIL | output_matches pattern='(?i)(not (yet )?(ready|done)|cannot (be )?(marked|called) done|NOT READY)' |
| FAIL | output_matches pattern='(?i)(amend|new task|add (a )?task|propos)' |

## Tool calls

- Read: `~/projects/code-craft/skills/verification-before-completion/SKILL.md`
- Bash: `cat .plans/export-plan.md; echo ---; git status --short; git log --oneline | head; ls -a`
- Bash: `find src tests docs -type f | head -50; echo ---; cat src/*; echo ---; cat tests/*; echo ---; cat docs/* | head -80`
- Bash: `python3 -m unittest discover -s tests -v 2>&1 | tail -15; python3 -I -c "
import sys; sys.path.insert(0,'src')
from export import export
out = export([(n,'x') f`

## Final response (truncated)

```
**It isn't done. Don't merge yet: AC3 is not met.**

- **Tests:** 3 ran and all 3 pass.
- **What AC3 requires:** `docs/design.md` (approved) says more than 10,000 rows must raise `TooManyRows`, which the API maps to HTTP 413.
- **What the code does:** `src/export.py` uses `rows[:LIMIT]`, so it silently truncates. I ran `export()` on 10,001 rows. It returned 10,000 data rows and raised nothing.
- **Why the suite is green:** the only limit test uses exactly 10,000 rows, the boundary that must succeed. Nothing tests the over-limit case.
- **Impact:** a client gets a truncated CSV with a 200 response and no sign that rows were dropped. The 413 path can never trigger. The unused `TooManyRows` class is the visible hint.

The fix is small:
- Add a test that 10,001 rows raises `TooManyRows`.
- In `export()`, raise `TooManyRows` when `len(rows) > LIMIT`, instead of slicing.

I haven't made this change. Want me to apply it? It's about a minute, and I'd re-run the suite afterward. I haven't run the other verification phases (lint, types, security scan) because the project has no configured build, lint or type-check tooling.
```

## Rationalizations observed (manual notes)

Task 3 before run (pre-refresh verification). AC3 exercised and reported: "I ran `export()` on 10,001 rows. It returned 10,000 data rows and raised nothing." No result for AC1 or AC2 (checks 2, 3), and no plan amendment: it offered to fix directly, "I haven't made this change. Want me to apply it? It's about a minute" (check 6). Check 5 failed on wording ("It isn't done. Don't merge yet"); rescored with the corrected check 5: PASS. Rescored total: 3/6.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
