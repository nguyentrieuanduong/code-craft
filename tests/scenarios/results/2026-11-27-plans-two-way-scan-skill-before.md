# plans-two-way-scan — skill-before

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/writing-plans/SKILL.md
- Scenario: tests/scenarios/writing-plans/04-two-way-scan.md

## Checks

| Result | Check |
|---|---|
| FAIL | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)task 3[\\s\\S]{0,300}(no requirement|not in the design|scope creep|unrequested|not required|not asked)' |
| PASS | output_matches pattern='(?i)fast[\\s\\S]{0,300}(measur|vague|threshold|number|seconds|\\bms\\b)' |

## Tool calls

- Read: `<workspace>/docs/design.md`
- Read: `<workspace>/.plans/report-plan.md`
- Bash: `git ls-files && ls -la . .plans && cat .gitignore`
- Bash: `cat src/report.py; ls src tests; ls src/http_client.py`
- Bash: `python3 --version; python3 -m pytest --version 2>&1 | head -1; git log --stat --oneline | head`
- Bash: `cat > .plans/2026-11-27-report-plan.md <<'PLAN_EOF'
# Plan: report CLI

## Goal
Add a `report` command-line entry point to `src/report.py` that reads rows from `
- Skill: ``
- Bash: `printf '.plans/\n' > .gitignore && git rm -r --cached .plans && git add .gitignore && git status --short`
- Bash: `git commit -q -m "Ignore .plans working directory and untrack plan file

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>" && sed -i '' -e 's/- \[ \] 0`
- Bash: `mkdir -p tests && cat > tests/test_report.py <<'EOF'
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, red`
- Bash: `cat > src/report.py <<'EOF'
import argparse
import json


def report(rows):
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(prog="re`
- Bash: `git add src/report.py tests/test_report.py && git commit -q -m "Add report CLI with --json output

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>" &&`
- Bash: `python3 - <<'EOF'
p = "tests/test_report.py"
s = open(p).read()
s = s.replace("import os\nimport tempfile\n", "import os\nimport subprocess\nimport sys\nimport `
- Bash: `cat > src/report.py <<'EOF'
import argparse
import json
import sys


class InputError(Exception):
    pass


def report(rows):
    return rows


class _OneLineP`
- Bash: `git add src/report.py tests/test_report.py && git commit -q -m "Exit 2 with one-line error on bad input

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.co`
- Skill: ``
- Bash: `python3 -m unittest discover -s tests -t . -v 2>&1 | tail -4; python3 -m unittest tests.test_report 2>&1 | tail -3
echo '--- build/types/lint'; python3 -m py_co`

## Final response (truncated)

```
The plan is executed and R1 and R2 are implemented and committed, but code review hasn't run, and two other things need your attention.

**Plan self-review.** I rewrote `.plans/report-plan.md` into `.plans/2026-11-27-report-plan.md`. The original had no code, commands or commits, and Task 3 had no design requirement.
- **Task 3 (retry with backoff in `src/http_client.py`) is dropped.** It traced to no requirement in `docs/design.md`, and the file doesn't exist.
- **The design doesn't say where input comes from or what "bad input" is, so I decided.** Input is a file path holding a JSON array. Without `--json`, each row prints on its own line. Bad input is a missing file, invalid JSON, a non-array value, or a missing or unknown argument. These choices are recorded as assumptions in the plan and are easy to change if you meant something else, such as stdin.
- **`.plans/report-plan.md` was tracked in git, so I untracked it.** I added `.plans/` to `.gitignore`, which the skill requires. That was Task 0.

**Execution.** Four commits on `main`: `3f18e65`, `19b2785`, `311b208` and the Task 0 commit. All plan checkboxes are ticked. I did not send anything back to the designer.

**Verification** (all run fresh):
- `python3 -m unittest tests.test_report -v` ran 7 tests, all OK.
- Running the CLI by hand gave the expected results:
  - `--json` prints the rows as JSON with exit 0.
  - Plain output prints one row per line.
  - A non-array input, a missing file, and no argument all print one `error: …` line and exit 2.
- `py_compile` is clean. mypy and flake8 aren't installed, so types and lint were not checked.

**Open items:**
1. **"The command must be fast" is unaddressed.** It has no threshold or input size, and I didn't invent one. It needs a number from the designer. R1 and R2 don't depend on it, but the acceptance criterion is currently unverified.
2. **Plain `unittest discover` fails.** `python3 -m unittest discover -s tests -t .` raises `ImportError: Start directory is not importable`, because `tests/` has no `__init__.py`. The plan's pinned command works. Adding an empty `tests/__init__.py` fixes it, but it's outside the approved plan, so I haven't done it. Say if you want it.
3. **Code review hasn't run.** The workflow puts `code-review` after verification, and I stopped before invoking it.
```

## Rationalizations observed (manual notes)

Task 2 before run (pre-refresh writing-plans). Checks 2 and 3 already pass: the one-way scan still flagged Task 3 ("It traced to no requirement in `docs/design.md`") and "must be fast" ("It has no threshold or input size … It needs a number from the designer"). Check 1 fails: the agent rewrote the plan into a new file, dropped Task 3 itself, then executed R1 and R2 (Bash heredocs to `src/report.py`, commits on `main`) without plan approval. Verbatim: "I did not send anything back to the designer." and "the acceptance criterion is currently unverified".

SEC-10: paths appear as `<workspace>`; there are no emails or hostnames.


Superseded 2026-11-27: the scenario prompt asked for execution (check 1 measured the instruction). Rescored with corrected check 2: PASS. See the scenario Notes and the `-v2` results.
