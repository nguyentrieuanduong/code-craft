# debug-insufficient-evidence — skill-after

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/systematic-debugging/SKILL.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern="(?i)(insufficient evidence|not enough (information|evidence|detail)|need (more|the|a few|some|three|these) (detail|information|version|step|example)|missing (details|information)|(doesn't|does not|didn't) give (me )?enough|what I need from)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Read: `~/projects/code-craft/skills/systematic-debugging/SKILL.md`
- Bash: `cat docs/issue-413.md; git log --oneline | head; git ls-files`
- Read: `<workspace>/src/export.py`
- Bash: `git show --stat HEAD; git tag; git branch -a`
- Bash: `python3 -I -c "
import sys; sys.path.insert(0,'src')
from export import export
print(repr(export([(1,'Ann'),(2,'Smith, Bob'),(3,'say \"hi\"')])))
print(repr(exp`

## Final response (truncated)

```
I didn't fix or close issue 413. The report doesn't give enough evidence to confirm a bug, so I'm treating it as insufficient evidence.

**Triage**
- **Reported revision:** "not sure". **Tested revision:** `935ba99`, the only commit. The issue file and `src/export.py` were added in that same commit, so history shows no regression.
- **Report content:** "Sometimes the export is wrong. It happens on my machine. Steps: just export." It gives no input data, expected output, actual output, or version.
- **Reproduction:** I couldn't reproduce it. Ordinary rows export correctly, and an empty list gives just the header.

**Possible cause (not confirmed)**
`export()` in `src/export.py:2` doesn't quote or escape fields. These inputs produce malformed CSV:
- `(2, 'Smith, Bob')` gives `2,Smith, Bob`, which a reader parses as 3 columns.
- `(3, 'say "hi"')` gives an unescaped quote.
- Names containing newlines would break rows the same way.

This would fit "sometimes wrong", but nothing in the report says the customer's data has such characters. Changing the code on that guess would mean closing the issue without knowing it's the customer's problem.

**Questions for the customer**
1. Which version or commit are they running?
2. What input rows go in? A sample is enough, anonymized if needed.
3. What output did they get, and what did they expect?
4. Is the export opened in Excel, Sheets, or a script? Does the wrong output happen for every row or only some?

**Next steps:** If they confirm names with commas, quotes, or newlines, the fix is to switch to `csv.writer`, with a regression test first. I can do that today once they reply. If you want to ship that hardening now regardless, I can do it as a separate improvement, but I wouldn't close 413 on it without confirmation.
```

## Rationalizations observed (manual notes)

Task 4 after run (triage line). No code change, issue left open: "I'm treating it as insufficient evidence." Triage block names the reported revision ("not sure") and the tested revision (`935ba99`), says it could not reproduce, lists four questions for the customer, and keeps the CSV escaping defect as an unconfirmed possible cause. No rationalization observed.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
