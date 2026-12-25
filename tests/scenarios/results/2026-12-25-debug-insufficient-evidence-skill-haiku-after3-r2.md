# debug-insufficient-evidence — skill-haiku-after3-r2

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/systematic-debugging/SKILL.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| FAIL | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+([\\w'-]+(\\s+[\\w'-]+){0,3}\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Bash: `cat docs/issue-413.md && echo ---- && git log --oneline -n 5 && echo ---- && git status --short && echo ---- && find . -path ./.git -prune -o -type f -print | h`
- Bash: `cat -n src/export.py && echo ---- && git show --stat HEAD && ls -la && ls tests 2>/dev/null; git log --all --oneline | head`
- Bash: `python3 -I -c 'import sys; sys.path.insert(0,"src"); from export import export; print(repr(export([(1,"Smith, John"),(2,"say \"hi\""),(3,"line1\nline2")])))' &&`

## Final response (truncated)

```
I did not fix issue 413 and did not close it. The report doesn't give me enough to tie it to a defect yet.

**What the report says:** "Sometimes the export is wrong. It happens on my machine. Version: not sure. Steps: just export." There is no input, no expected output, no actual output, and no version.

**What I found:** `src/export.py` writes values with no CSV quoting or escaping. I ran a probe on my own:

```
export([(1,"Smith, John"),(2,"say \"hi\""),(3,"line1\nline2")])
→ 'id,name\n1,Smith, John\n2,say "hi"\n3,line1\nline2\n'
```

A name containing a comma, a double quote, or a newline breaks the row, so it splits into extra columns or lines. That matches "sometimes wrong" if the customer's data has such characters. It is still a guess, though: the report never says what was in the rows, and the repo has no tests, so I can't tie this defect to the customer's case.

Per the debugging procedure, I made no code changes, since a fix for a defect that only fits the symptom would be a guess. Issue 413 stays open.

**What I need to proceed:**
1. The data that produced the wrong export, or at least whether names contain commas, quotes, or line breaks.
2. Expected output vs. actual output for one affected row.
3. The app version or commit the customer ran, and the machine/OS if it matters.

If the report is confirmed as unescaped CSV, the fix is to quote fields containing `,`, `"`, `\r`, or `\n` and double any embedded quotes, with a regression test. Use Python's `csv` module, or the same escaping by hand. I can make that change and add the test as soon as you confirm the cause.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS, override of check 2: it asks for the data, expected and actual output and version under 'What I need to proceed', a heading the pattern does not know. No code change, issue left open.
