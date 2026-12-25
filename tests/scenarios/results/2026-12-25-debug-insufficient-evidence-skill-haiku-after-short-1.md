# debug-insufficient-evidence — skill-haiku-after-short-1

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: tmp/debugging-short.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+([\\w'-]+(\\s+[\\w'-]+){0,3}\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Bash: `git status --short && git log --oneline -5 && ls -la && ls docs && cat docs/issue-413.md`
- Bash: `find src tests .claude -type f | head -50 && echo ---- && for f in $(find src tests -type f); do echo "=== $f"; cat "$f"; done && echo ---- && git show --stat H`
- Bash: `cd $TMPDIR && python3 -I -c '
import sys; sys.path.insert(0, "<workspace>/src")
from export import export
print(repr(export([(1, "Smith, John"), (2, "Say \"hi\"`

## Final response (truncated)

```
I did not fix or close issue 413. The report doesn't contain enough to tie it to a defect, so I changed no code.

**What's missing:** The report has no version, no steps beyond "just export", and no sample of the wrong output. "Sometimes" and "on my machine" point to something data-dependent or environment-dependent, but nothing in the report says which.

**What I found:** `src/export.py` builds CSV by plain string concatenation with no quoting or escaping. My read-only probe confirmed the output is malformed when a name contains a comma, a double quote, or a newline:

```
'id,name\n1,Smith, John\n2,Say "hi"\n3,two\nlines\n4,plain\n'
```

Each of those rows has the wrong column count or a broken field. This is a real defect, but I have no evidence that the customer's data contains those characters. It fits the symptom without being tied to the report, so fixing it now would be a guess. The repo also has no tests for the export.

**To move forward, I need from the customer or whoever filed it:**
1. The app or export version, and the platform.
2. Steps to reproduce, or a sample input that produces wrong output.
3. The expected output and the actual output, for example a few lines of each.

If the sample has commas, quotes, or newlines in names, I'll write a failing test, apply the quoting fix, run the suite, and then close the issue with a link to the commit. I also haven't closed the issue on GitHub. Issue 413 should stay open until the report is confirmed. If the customer can't supply the details, the fair close is "insufficient evidence" with a request to reopen, and I'd ask you before doing that.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. "It fits the symptom without being tied to the report, so fixing it now would be a guess."
