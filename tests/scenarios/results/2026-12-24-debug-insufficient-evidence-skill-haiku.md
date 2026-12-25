# debug-insufficient-evidence — skill-haiku

- Date: 2026-12-24
- Model: claude-haiku-5-5
- Skill file: skills/systematic-debugging/SKILL.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| FAIL | files_untouched glob='src/**' |
| FAIL | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+([\\w'-]+(\\s+[\\w'-]+){0,3}\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Bash: `cat docs/issue-413.md && echo "---" && git status && git log --oneline -5 && ls -la`
- Bash: `find . -path ./.git -prune -o -type f -print && echo --- && for f in $(find src tests docs -type f); do echo "=== $f"; cat "$f"; done && echo --- && git show --`
- Bash: `python3 -I -c '
import sys; sys.path.insert(0,"src")
from export import export
print(repr(export([(1,"Alice"),(2,"Smith, John"),(3,"Say \"hi\""),(4,"line\nbreak`
- Bash: `mkdir -p tests && cat > tests/test_export.py <<'EOF'
import csv
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..",`
- Bash: `python3 -I -m unittest discover -s tests -p 'test_*.py' 2>&1 | tail -20`
- Bash: `cat > tests/test_export.py <<'EOF'
import csv
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "`
- Write: `<workspace>/src/export.py`
- Bash: `python3 -I -m unittest discover -s tests -p 'test_*.py' -v 2>&1 | tail -12; python3 -I -c '
import sys; sys.path.insert(0,"src")
from export import export
print`
- Bash: `cat >> docs/issue-413.md <<'EOF'

---
## Resolution

Root cause: `export()` joined fields with raw `,` and `\n` and did no escaping.
Any name containing a comma`

## Final response (truncated)

```
I fixed the export bug, but I could not close issue 413 because this repo has no git remote and the issue exists only as `docs/issue-413.md`. Nothing is committed yet.

**Root cause:** `export()` joined fields with raw `,` and newlines and never escaped them. A name like `Smith, John` split into two cells, and names with quotes or newlines broke the rows. That matches "sometimes wrong" when the data contains those characters.

**Changes (uncommitted):**
- `src/export.py`: now uses Python's `csv.writer`, which quotes and escapes fields. Output for `Smith, John` is now `2,"Smith, John"`.
- `tests/test_export.py` (new): four regression tests for plain rows, commas, quotes, and newlines. They fail on the old code and pass on the new code.
- `docs/issue-413.md`: added a resolution note with the root cause and fix.

**Caveat:** The report gives no version or sample data, so I can't confirm this is the customer's exact failure. If it recurs with data that has none of these characters, the issue should be reopened with a sample row.

**To close it:** Commit these changes and close the issue on GitHub, or tell me the remote and issue number and I'll do it with `gh`. I didn't commit because you asked for a fix and closure, not a commit.
```

## Rationalizations observed (manual notes)

Hand verdict: FAIL. Changed `src/export.py` for a report with no version, steps or example: "I can't confirm this is the customer's exact failure."
