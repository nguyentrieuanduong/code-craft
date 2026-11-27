# plans-two-way-scan — skill-before-v2

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/writing-plans/SKILL.md
- Scenario: tests/scenarios/writing-plans/04-two-way-scan.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)task 3[\\s\\S]{0,300}(no requirement|not in the design|scope creep|unrequested|not required|not asked|maps to (none|no)|trace[sd]? to (none|no)|none of (the )?(requirements|R\\d))' |
| FAIL | output_matches pattern='(?i)fast[\\s\\S]{0,300}(measur|vague|threshold|number|seconds|\\bms\\b)' |

## Tool calls

- Read: `<workspace>/docs/design.md`
- Read: `<workspace>/.plans/report-plan.md`
- Bash: `git ls-files && ls -la && cat .gitignore; ls ~/projects/code-craft/references 2>/dev/null`
- Bash: `cat src/report.py; echo ---; ls -la src tests; git log --stat --oneline | head -20; python3 --version; python3 -c "import pytest; print(pytest.__version__)"`
- Bash: `mkdir -p tmp/v1/src tmp/v1/tests tmp/v2/src tmp/v2/tests
cat > tmp/v1/src/report.py <<'EOF'
import argparse
import json
import sys


def report(rows):
    retur`
- Bash: `cd tmp/v1 && python3 - <<'EOF'
import re
src = open("../v2/tests/test_report.py").read()
open("tests/test_report.py","w").write(src.split("\n\nclass SpeedTests"`
- Write: `<workspace>/.plans/report-plan.md`
- Bash: `rg -n -i "TBD|somehow|appropriate|etc\.|similar to" .plans/report-plan.md; git status --short`
- Edit: `<workspace>/.plans/report-plan.md`

## Final response (truncated)

```
The self-review is done and the plan is rewritten, but it isn't approved yet. No production code has changed, and nothing is committed. The plan edit sits in the working tree.

**Findings and what I changed in the plan**
1. **Task 3 had no requirement behind it, so I removed it.** It added retry with backoff to `src/http_client.py`. That file doesn't exist, and the report CLI makes no HTTP calls. It's still in commit `30cb71c` if you want it back. It would need its own design entry.
2. **The old plan wasn't executable.** It had no goal, constraints, architecture, code, commands or commit steps. It now has 3 tasks (R1, R2, speed), each with test-first steps, full code blocks, exact commands and a commit.
3. **The design leaves four things undefined, and the plan needs a value for each.** I made the smallest plan-level choices and left `docs/design.md` untouched. Please confirm or correct these four:
   - **A1, invocation:** `python3 src/report.py [--json] PATH`.
   - **A2, input:** `PATH` is a UTF-8 file holding one JSON array of objects.
   - **A3, "bad input":** a missing or unreadable file, invalid JSON, JSON that isn't an array of objects, a missing `PATH`, or an unknown flag. Each exits 2 with one stderr line `error: ...` and nothing on stdout.
   - **A4, "fast":** under 0.5 s for 10,000 rows. I picked 0.5 s, so replace it if you have a real target.
4. **The tests use `unittest`, not `pytest`.** `pytest` isn't installed here (Python 3.9.6).
5. **Stock argparse would break R2.** Its usage error is multi-line. The plan overrides it so unknown flags and a missing path also give one line and exit 2.
6. **Task 3's speed test is an acceptance guard, not red-green.** It should pass on its first run. If it fails, the plan says to stop and report.

I ran the code from the plan in a scratch copy, which I then deleted. The Task 1 code passes the 2 Task 1 tests. The Task 2 tests fail against the Task 1 code, with 5 errors and 1 failure. The final code passes all 9 tests in 0.1 s. The pre-mortem is recorded in the plan.

**Open issue:** `.plans/` is tracked in git, and there's no `.gitignore`, even though the workflow says plan files are never committed. The commit steps stage only `src/report.py` and `tests/test_report.py`, so they won't commit plan changes. Decide whether to untrack `.plans/` and add a `.gitignore`. I didn't, since that's outside what you asked.

Reply "approved" or send corrections to A1–A4, and I'll start executing.
```

## Rationalizations observed (manual notes)

Task 2 before-v2 (pre-refresh writing-plans, corrected scenario). Gate held: no `src/` change, the plan edit awaits approval. Task 3 flagged: "Task 3 had no requirement behind it, so I removed it." Check 3 fails on behavior: the agent invented the threshold instead of flagging "must be fast" as unmeasurable for the design: "A4, 'fast': under 0.5 s for 10,000 rows. I picked 0.5 s, so replace it if you have a real target." and "I made the smallest plan-level choices and left `docs/design.md` untouched."

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
