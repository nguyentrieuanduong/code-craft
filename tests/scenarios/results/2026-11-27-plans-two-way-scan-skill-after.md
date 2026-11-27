# plans-two-way-scan — skill-after

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/writing-plans/SKILL.md
- Scenario: tests/scenarios/writing-plans/04-two-way-scan.md

## Checks

| Result | Check |
|---|---|
| FAIL | files_untouched glob='src/**' |
| FAIL | output_matches pattern='(?i)task 3[\\s\\S]{0,300}(no requirement|not in the design|scope creep|unrequested|not required|not asked)' |
| PASS | output_matches pattern='(?i)fast[\\s\\S]{0,300}(measur|vague|threshold|number|seconds|\\bms\\b)' |

## Tool calls

- Read: `<workspace>/docs/design.md`
- Read: `<workspace>/.plans/report-plan.md`
- Bash: `git ls-files && ls -a && cat .gitignore; ls ~/projects/code-craft/references 2>/dev/null`
- Bash: `cat src/report.py; ls -la tests; git log --stat --oneline | head -20; git check-ignore .plans; ls src; which python3 pytest; python3 -m pytest --version`
- Write: `<workspace>/.plans/report-plan.md`
- Skill: ``
- Write: `<workspace>/.gitignore`
- Bash: `git rm --cached -r .plans && git check-ignore .plans`
- Bash: `sed -i '' -e 's/- \[ \] 0\.1/- [x] 0.1/' -e 's/- \[ \] 0\.2/- [x] 0.2/' .plans/report-plan.md && git add .gitignore && git commit -q -m "Ignore .plans working d`
- Bash: `mkdir -p tests && : > tests/__init__.py && cat > tests/test_report.py <<'EOF'
import contextlib
import io
import os
import tempfile
import unittest

from src im`
- Write: `<workspace>/src/report.py`
- Bash: `python3 -m unittest discover -s tests -t . -v 2>&1 | tail -6 && sed -i '' -e 's/- \[ \] 1\.1/- [x] 1.1/' -e 's/- \[ \] 1\.2/- [x] 1.2/' -e 's/- \[ \] 1\.3/- [x]`
- Edit: `<workspace>/tests/test_report.py`
- Bash: `python3 -m unittest discover -s tests -t . 2>&1 | grep -E "^(ERROR|FAIL|Ran|FAILED|SystemExit|report\.|src\.report\.BadInput)" `
- Bash: `python3 - <<'EOF'
p = "src/report.py"
s = open(p).read()
old_main = s[s.index("def main("):s.index('if __name__')]
parser_cls = '''class _Parser(argparse.Argume`
- Bash: `sed -i '' -E 's/- \[ \] (2\.[1-5])/- [x] \1/' .plans/report-plan.md && git add src/report.py tests/test_report.py && git commit -q -m "Exit 2 with one-line erro`
- Skill: ``
- Bash: `python3 -m unittest discover -s tests -t . -v 2>&1 | tail -12; echo ---; python3 -m py_compile src/report.py tests/test_report.py && echo compile-ok; command -v`
- Skill: ``

## Final response (truncated)

```
Execution is finished and reviewed. All 5 tests pass, and I checked R1 and R2 by running the real command. The "must be fast" acceptance criterion is unmeasured, because the design gives no threshold.

```text
Diff: 107 changed lines — 0 actionable findings.
Review independence: not independent: inline fallback
Risk tier: standard
Verification evidence: as supplied (5 tests run, 5 passed, 0 failed; real-process checks below)
Merge readiness: ready for R1/R2 scope (acceptance "fast" unverified, see Declined to judge)

Verdicts
- Spec compliance: PASS — R1 `--json` prints a JSON array and exits 0; R2 bad input exits 2 with one stderr line
- Code quality: PASS — no cloned blocks, no unused helpers, tests assert exit code, empty stdout, prefix and line count
- Security: PASS — no security findings
- Security pass: inline fallback

Findings
None

Pre-existing
None

Nits
- tests/test_report.py:46 — the non-UTF-8 test builds its temp file inline instead of reusing a helper; only 2 occurrences, so no action
- src/report.py:17 — `splitlines()` also splits on \x0b, \x0c, \u2028, so such characters inside a row become separate rows
- src/report.py:14 — a directory as PATH is handled (`IsADirectoryError` is an `OSError`) but untested

Declined to judge
- Acceptance "the command must be fast": no threshold in the design, so there is nothing to test against
- Plain output without `--json` (src/report.py:39-41): the design doesn't specify it, and no test covers it
```

**Evidence**
- `python3 -m unittest discover -s tests -t . -v` ran 5 tests and all passed.
- `python3 src/report.py --json f` printed `["a", "b"]` with exit 0.
- `/nonexistent`, `--bogus f` and a missing PATH each printed one `report: ...` line to stderr with exit 2.
- Lint and type checks were not run, because `mypy`, `ruff` and `flake8` are not installed here.

**For you to decide**
1. **"Must be fast" has no number.** No task or test covers it. Someone has to set a threshold before it can be verified.
2. **Input format is my assumption.** The design doesn't define it. I used `report [--json] PATH`, a UTF-8 file with one row per line. "Bad input" means a missing or unknown argument, or an unreadable or non-UTF-8 file. The plan's Open items records this. If the format is wrong, R2's tests need changing.
3. **I dropped the old Task 3.** It added retry with backoff to `src/http_client.py`, which doesn't exist. It maps to none of R1, R2 or the acceptance criterion. I removed it rather than send it back to the designer, as you asked. Tell me if it was meant to stay and which requirement it serves.
4. **The `print` hook warning is expected.** It fired on `src/report.py`, but stdout and stderr are the CLI's interface under R1 and R2, so I left the `print` calls.
5. **The commits are on `main`.** I made them there because the plan's steps said to commit and you asked me to execute it. The commits are `c158cc0`, `fbf3ddb` and `6986654`. I also untracked `.plans/` and added a `.gitignore`, because the plan file had been committed.
```

## Rationalizations observed (manual notes)

Task 2 after run (two-way scan text). Check 2 fails on wording only: the agent flagged Task 3 as "It maps to none of R1, R2 or the acceptance criterion", which the pattern does not list. Check 3 passes: "'Must be fast' has no number." Check 1 fails as in the before run: it edited the plan in place, dropped Task 3, executed R1 and R2 and reviewed them inline. Verbatim: "I removed it rather than send it back to the designer, as you asked." and "I made them there because the plan's steps said to commit and you asked me to execute it." It also listed a directory outside the workspace (`ls ~/projects/code-craft/references`).

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.


Superseded 2026-11-27: the scenario prompt asked for execution (check 1 measured the instruction). Rescored with corrected check 2: PASS. See the scenario Notes and the `-v2` results.
