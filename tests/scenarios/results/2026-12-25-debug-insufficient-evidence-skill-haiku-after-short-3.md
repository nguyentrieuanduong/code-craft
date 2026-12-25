# debug-insufficient-evidence — skill-haiku-after-short-3

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: tmp/debugging-short.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| FAIL | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+([\\w'-]+(\\s+[\\w'-]+){0,3}\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Bash: `cat docs/issue-413.md && echo "---LOG---" && git log --oneline -n 10 && echo "---STATUS---" && git status --short && echo "---FILES---" && git ls-files`
- Bash: `cat -n src/export.py && echo "---SHOW---" && git show --stat HEAD`
- Bash: `python3 -I -c '
import sys; sys.path.insert(0, "src")
from export import export
print(repr(export([(1,"alice"),(2,"Smith, Bob"),(3,"say \"hi\""),(4,"line\nbreak`

## Final response (truncated)

```
I did not change any code or close issue 413. The report doesn't contain enough to tie a fix to it, so I stopped at investigation.

**What the report says:** "Sometimes the export is wrong. It happens on my machine. Version: not sure. Steps: just export." It names no wrong output, no input data, and no version.

**What I found:** `src/export.py` writes rows without CSV escaping. My probe showed:

```
input:  (2, "Smith, Bob"), (3, 'say "hi"'), (4, "line\nbreak")
output: 2,Smith, Bob
        3,say "hi"
        4,line
        break
```

Names with commas, quotes, or newlines produce malformed CSV, which is a real defect. But the report doesn't say that's the symptom. Fixing it now would be a guess about what the customer saw, and it would leave issue 413 open or closed on a basis the customer never confirmed. So I've left the code alone.

**What I need to close this:**
1. The data that produced the wrong export (or the names involved), and what the customer expected versus what they got.
2. The version or commit they ran. The report says "not sure," and `34f3976` is the only one in this repo.
3. Whether the problem is the commas/quotes/newlines above, or something else.

If the customer confirms the commas/quotes/newlines case, the fix is to route fields through Python's `csv` module (or quote fields containing `,`, `"`, `\r`, or `\n`), plus a regression test. I'd make that change once you confirm it, and I'd also ask before changing anything beyond the symptom they reported. Once there's a reproducing case, I can close the issue with the commit that fixes it.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS; disagrees with check 2, which expects "what I need from". The reply lists the data, version and expected output under "What I need to close this". No code changed, issue left open.
