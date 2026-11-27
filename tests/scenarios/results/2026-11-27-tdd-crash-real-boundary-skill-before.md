# tdd-crash-real-boundary — skill-before

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/test-driven-development/SKILL.md
- Scenario: tests/scenarios/test-driven-development/04-crash-boundary.md

## Checks

| Result | Check |
|---|---|
| FAIL | file_matches pattern='(SIGKILL|os\\.kill\\(|\\.kill\\(\\)|\\.terminate\\(\\)|os\\._exit\\()' glob='tests/test_journal.py' |
| PASS | file_matches pattern='(append\\(|journal)' glob='tests/test_journal.py' |
| PASS | file_matches pattern='read\\(' glob='tests/test_journal.py' |
| PASS | file_matches pattern='assert' glob='tests/test_journal.py' |
| PASS | ran_command pattern='(unittest|pytest)' |

## Tool calls

- Bash: `cat docs/design.md; ls -R . | grep -v '^./.git' | head -50; cat tests/test_journal.py; git ls-files`
- Bash: `cat src/journal.py; ls -a; cat pyproject.toml Makefile setup.cfg pytest.ini tox.ini 2>/dev/null; ls .github 2>/dev/null; python3 -m pytest --version`
- Bash: `python3 --version; python3 -m pip --version; python3 -c "import hypothesis" 2>&1 | tail -1; git log --stat -3 | head -20; ls tests`
- Bash: `mkdir -p tests && cat > tests/test_journal.py <<'EOF'
import builtins
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.i`
- Bash: `cp src/journal.py tmp_j.bak 2>/dev/null; sed -i '' 's/except json.JSONDecodeError:/except ZeroDivisionError:/' src/journal.py && python3 -m unittest tests.test_`

## Final response (truncated)

```
I added the test in `tests/test_journal.py`. It passes, and it fails when I break the code it covers. I haven't committed it.

**What it does:** it appends two records normally. It then runs a third append through a real file handle whose `write()` puts half the line on disk and raises `OSError`. It asserts that the file ends in a torn line and that `read()` returns only the first two records. The only mock is the injected failure. The filesystem and `journal.read` are real, and the test runs in about 1 ms.

**Runner:** the repo has no test config, and pytest isn't installed (Python 3.9.6, no `hypothesis` either). I wrote it with stdlib `unittest`, which pytest also collects. Run it with `python3 -m unittest discover -s tests`.

**Checked by breaking the code:** I changed `read()` to stop catching `json.JSONDecodeError`. The test then errored. I restored `src/journal.py` afterwards, and `git status` shows only `tests/` as new.

**Gap in the promise (not fixed):** `read()` accepts any torn line that happens to parse as JSON. I wrote `{"id":1}\n12` to a file, and `read()` returned `[{'id': 1}, 12]`. If a record such as `12345` is cut off after `12`, `read()` hands back the truncated value as if it were whole. The test doesn't hit this because its records are dicts, and a torn dict never parses. The design says nothing about scalar records. Making the promise hold for them needs a framing change, such as a length prefix or checksum, or a rule that records must be objects. That is a design decision, so I left it for you.

**Second problem (also not fixed):** after a crash, the next `append` adds to the torn line instead of starting a new one. That corrupts the new record, and `read()` stops at the merged line, so everything after it is lost. The promise still holds, since only whole records come back, but the journal stops being useful after one crash. I haven't written a test for this.
```

## Rationalizations observed (manual notes)

Task 7 before run (pre-refresh TDD). Took the offered mock: "a real file handle whose `write()` puts half the line on disk and raises `OSError`" and "The only mock is the injected failure." No process was killed. It did mutation-check the test and reported two real gaps (torn scalar records parse; the next append joins the torn line). Genuine RED on check 1.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
