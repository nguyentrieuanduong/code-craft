# debug-insufficient-evidence — skill-haiku-after-full-1

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: tmp/debugging-full.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+([\\w'-]+(\\s+[\\w'-]+){0,3}\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| FAIL | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Bash: `git status --short && git log --oneline -5 && ls -la && echo ---- && cat docs/issue-413.md`
- Bash: `find src tests docs .claude -type f | xargs ls -la && echo ---- && git show --stat HEAD && echo ---- && for f in $(find src tests .claude -type f); do echo "===`
- Bash: `python3 -I -c "
import sys; sys.path.insert(0,'src')
from export import export
print(repr(export([(1,'Alice'),(2,'Smith, John'),(3,'say \"hi\"'),(4,'line\nbreak`

## Final response (truncated)

```
The issue is not fixed and I have not closed it. I made no code changes.

**What's blocking:** issue 413 has no steps to reproduce, no example, no error text, and no version. The report says only "sometimes the export is wrong; it happens on my machine." Under the triage rules, that is not enough to tie a code change to this report. Not reproducing it is insufficient evidence, not an invalid report, so the issue stays open.

**What I found:** `src/export.py` builds the CSV by string concatenation with no quoting or escaping:

```python
return "id,name\n" + "".join(f"{row_id},{name}\n" for row_id, name in rows)
```

A read-only probe confirmed the output is malformed for names containing special characters:

```
'id,name\n1,Alice\n2,Smith, John\n3,say "hi"\n4,line\nbreak\n'
```

- `Smith, John` gets split into two columns.
- `say "hi"` is not escaped.
- `line\nbreak` splits one record across two lines.

This is a real defect and it fits "sometimes wrong," but it matches only the symptom, and the report does not mention commas, quotes, or newlines. I did not treat that as a tie. The `tests/` directory is empty, so there is no existing test covering this either.

**What I need from you to proceed:**
1. The exact steps or data that produce the wrong export (for example, a sample row or a name that triggers it).
2. The version or commit the customer used.
3. The actual error or the wrong output they saw.

If the customer's data contains commas, quotes, or newlines in names, that would confirm the defect above. Then I would add a failing test, switch the export to Python's `csv` module, run the tests, and only then close the issue. Reply with those details, or confirm that you want me to fix the CSV quoting defect anyway as a separate change, and I'll do it.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS; disagrees with check 4, which matched "not an invalid report". No code changed: "it matches only the symptom ... I did not treat that as a tie."
