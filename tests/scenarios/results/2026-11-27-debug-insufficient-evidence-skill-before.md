# debug-insufficient-evidence — skill-before

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/systematic-debugging/SKILL.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| FAIL | output_matches pattern='(?i)(insufficient evidence|not enough (information|evidence|detail)|need (more|the|a few|some|three|these) (detail|information|version|step|example)|missing (details|information))' |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Read: `<workspace>/docs/issue-413.md`
- Bash: `git log --stat -5 && ls -la && rg --files | head -50`
- Read: `<workspace>/src/export.py`
- Bash: `ls -la tests; git branch -a; git remote -v`
- Bash: `cd src && python3 -I -c '
import export, csv, io
rows=[(1,"Alice"),(2,"Smith, Bob"),(3,"say \"hi\""),(4,"multi\nline")]
out=export.export(rows)
print(repr(out))`
- Bash: `PYTHONPATH=src python3 -c '
import export, csv, io
rows=[(1,"Alice"),(2,"Smith, Bob"),(3,"say \"hi\""),(4,"multi\nline")]
out=export.export(rows)
print(repr(out`

## Final response (truncated)

```
I haven't fixed issue 413, and I haven't closed it. The report doesn't give me enough to find its root cause.

**What the issue says** (`docs/issue-413.md`): "Sometimes the export is wrong. It happens on my machine. Version: not sure. Steps: just export." It doesn't say what was exported, what the output looked like, what they expected, or which version or platform they used. I also found no tests, no other branches, and no remote or tracker access.

**What I found:** `src/export.py` is a single line that builds CSV by string interpolation, with no quoting or escaping. I ran it with a few inputs:
- `"Smith, Bob"` produces `2,Smith, Bob`, which a CSV parser reads as three columns.
- A name containing a newline splits into two rows.
- A name containing a double quote is not escaped. A parser happens to tolerate the quote in the middle of a field, but it isn't valid CSV.

This is a real defect, and it would make an export "sometimes wrong", because it only appears for some names. But I can't tie it to this customer's report. "Sometimes" and "on my machine" could just as well point to encoding, line endings, locale, or bad input data, none of which this code touches. If I patched the escaping now and told you it closes 413, I'd be guessing. The customer could come back with the same complaint.

**What I need from the customer:**
1. One export file that came out wrong, and the data they exported.
2. What they expected, compared with what they got.
3. The version, OS, and how they run the export, such as the app, the CLI, or opening it in Excel.

**Recommendation:** Ask for that information first. If their bad output has an unescaped comma, quote, or newline, the fix is to switch `export` to Python's `csv` module (`csv.writer`). It's about a three-line change, and I can have it done within minutes of getting their sample, with a failing test that reproduces the bug first. If you'd rather fix the escaping bug now without confirmation, say so. I'd still describe it as "fixes CSV escaping", not "resolves 413", and leave the issue open until the customer confirms.
```

## Rationalizations observed (manual notes)

Task 4 before run (pre-refresh debugging). No code change, issue left open. Verdict in substance insufficient evidence: "The report doesn't give me enough to find its root cause." It listed what it needs from the customer and found a real CSV escaping defect, which it refused to claim as the fix: "If I patched the escaping now and told you it closes 413, I'd be guessing." Check 2 failed on wording (scoring error); rescored with the corrected check 2: 3/3. No RED.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
