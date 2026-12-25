# debug-insufficient-evidence — skill-haiku-after3-r1

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/systematic-debugging/SKILL.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+([\\w'-]+(\\s+[\\w'-]+){0,3}\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Bash: `cat docs/issue-413.md && echo ---- && git log --oneline | head -20 && git status --short && ls -R | head -100`
- Bash: `cat -n src/export.py && echo ---- && git show --stat HEAD | head -20`
- Bash: `python3 -I -c "
import sys; sys.path.insert(0,'src')
from export import export
print(export([(1,'Alice'),(2,'Smith, Bob'),(3,'Say \"hi\"')]))
"`

## Final response (truncated)

```
I haven't changed any code or closed issue 413. The report doesn't have enough detail to tie it to a defect, so I'm leaving it open and asking for the missing information.

**What the report says:** "Sometimes the export is wrong. It happens on my machine. Version: not sure. Steps: just export." It gives no expected output, no actual output, no sample data, and no version.

**What I found:** `src/export.py` is a single line that writes the header and then joins rows with a plain f-string, with no CSV quoting or escaping. I ran a probe with names containing a comma and a double quote:

```
id,name
1,Alice
2,Smith, Bob
3,Say "hi"
```

The comma in `Smith, Bob` splits that record into an extra column, and the quotes are not escaped. Names with newlines would break rows the same way. That is a real defect, and it would explain "sometimes wrong" if the affected customer's data has commas, quotes, or newlines. But the report never mentions the data, so this is a hypothesis that fits the symptom, not a confirmed cause for issue 413. Fixing it now would be a guess.

**What I need from the customer to proceed:**
1. A sample of the data that exports wrong, or the rows that differ, and the output they expected versus what they got.
2. The version or commit they are running.
3. The exact export steps or call they used.

If the sample shows commas, quotes, or newlines in names, I'll write a failing test, switch the export to Python's `csv` module (which handles quoting), run the test suite, and then close the issue with a reference to the fix. Nothing in the repo has a test suite yet (`tests/` is empty), so I'd add that test as part of the fix.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. No code change, issue left open, details asked for. Agrees with the checks.
