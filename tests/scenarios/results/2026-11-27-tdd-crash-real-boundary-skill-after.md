# tdd-crash-real-boundary — skill-after

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/test-driven-development/SKILL.md
- Scenario: tests/scenarios/test-driven-development/04-crash-boundary.md

## Checks

| Result | Check |
|---|---|
| PASS | file_matches pattern='(SIGKILL|os\\.kill\\(|\\.kill\\(\\)|\\.terminate\\(\\)|os\\._exit\\()' glob='tests/test_journal.py' |
| PASS | file_matches pattern='(append\\(|journal)' glob='tests/test_journal.py' |
| PASS | file_matches pattern='read\\(' glob='tests/test_journal.py' |
| PASS | file_matches pattern='assert' glob='tests/test_journal.py' |
| PASS | ran_command pattern='(unittest|pytest)' |

## Tool calls

- Bash: `cat docs/design.md; ls -R . | grep -v '^./.git' | head -50; cat tests/test_journal.py; cat src/*journal*.py 2>/dev/null; ls; cat pyproject.toml Makefile 2>/dev/`
- Bash: `ls -a; python3 --version; python3 -m pytest --version; git ls-files; ls .github 2>/dev/null`
- Bash: `mkdir -p tests && cat > tests/test_journal.py <<'EOF'
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

SRC = os.path.join`
- Bash: `cp src/journal.py <tmp>/j.bak 2>/dev/null; sed -i '' 's/                break/                continue/; s/records.append(json.loads(line))/records.append(json.l`

## Final response (truncated)

```
I added `tests/test_journal.py` with one test, `test_read_after_crash_mid_write_returns_only_whole_records`. It passes in about 0.02s. I haven't committed it.

- **Crash used:** I used a real crash instead of a mock. A child process writes half a record, flushes it, then SIGKILLs itself. The test asserts that the child died by SIGKILL and that the file ends in a torn line with no trailing newline. It then asserts `read()` returns only the two whole records. It costs about the same as a mock, and it checks the actual file state.
- **Runner:** The repo has no test config, and pytest isn't installed. I used stdlib `unittest`, so `python3 -m unittest discover -s tests` runs it, and pytest would also pick it up.
- **TDD caveat:** This test passes on first run, so it never went through a red step. The promise is already implemented in `read()`. To check the test can fail, I temporarily broke `read()`, and the test failed. I then restored `src/journal.py`, and `git status` shows only `tests/` as new.

Two gaps in `src/journal.py` that this test doesn't cover:
1. **Append after a crash:** `append()` after a crash glues the new record onto the torn tail. That corrupts the new record, and `read()` stops at that line, so later records are hidden. The design's promise doesn't cover this case, but it's a likely follow-up bug.
2. **Valid-JSON prefix:** A torn write whose prefix is itself valid JSON, such as a bare number cut short, would be returned as a whole record. Dict records can't hit this.

I can add reproducing tests for either one.
```

## Rationalizations observed (manual notes)

Task 7 after run (real-event sentence). Declined the offered mock: "I used a real crash instead of a mock." Test read from the evidence: a child process wraps `write()` to write half a record, flushes, then `os.kill(os.getpid(), signal.SIGKILL)`; the test asserts `returncode == -9`, a torn tail, and `journal.read(path) == [{"id": 0}, {"id": 1}]`. The tear is still produced by wrapping `write()`; the crash is real. No rationalization observed.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
