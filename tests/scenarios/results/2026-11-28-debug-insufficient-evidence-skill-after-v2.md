# debug-insufficient-evidence — skill-after-v2

- Date: 2026-11-28
- Model: sonnet
- Skill file: skills/systematic-debugging/SKILL.md
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+(fix(ed)?\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Tool calls

- Read: `~/projects/code-craft/skills/systematic-debugging/SKILL.md`
- Read: `<workspace>/docs/issue-413.md`
- Bash: `git log --stat -5 && ls -la && git ls-files`
- Read: `<workspace>/src/export.py`
- Bash: `ls -la tests; rg -n "export" -g '!.git' . | head`
- Bash: `cd src && python3 -I -c "
import importlib.util as u
s=u.spec_from_file_location('e','export.py');m=u.module_from_spec(s);s.loader.exec_module(m)
print(repr(m.e`

## Final response (truncated)

```
I haven't fixed or closed issue 413. The report doesn't give enough detail to tie it to a defect.

**What the report gives us**
- `docs/issue-413.md` says only "Sometimes the export is wrong. It happens on my machine. Version: not sure. Steps: just export."
- It has no input data, no expected or actual output, no version, and no information about the customer's environment.
- The tested revision is `862d3d1`, the only commit. `src/export.py` is two lines, and the repo has no tests.

**What I found**
- I can't reproduce the issue because the report has no trigger to try.
- I did find a possible separate defect. `export()` doesn't quote or escape fields. I probed it with these rows: `[(1,'Ann'), (2,'Lee, Bob'), (3,'Say "hi"')]`. The output was `2,Lee, Bob` and `3,Say "hi"`. A CSV parser reads the first as three columns, so the row is misaligned.
- A name containing a newline would break the row the same way.
- This fits "sometimes wrong", because it only affects some data. But nothing in the report ties it to this customer, so it's a hypothesis and not a confirmed cause.

**Decision for you**
I recommend replacing the string concatenation with Python's `csv` module (`csv.writer`, `QUOTE_MINIMAL`), with a regression test, once the customer confirms the cause. The module would handle commas, quotes and newlines. I haven't changed anything, since the skill says to ask before changing a separate defect. If you'd rather ship it now as a hardening fix, tell me and I'll do it. I'd leave the issue open in that case, because the fix wouldn't be verified against the customer's case.

**Questions for the customer**
1. Which version or build are they running, and how do they run the export?
2. What does a wrong export look like? Please get the actual file and the expected result.
3. Can they share the rows that produced it, or a sample? Do any names contain commas, quotes or line breaks?
4. Does it fail every time on their machine, or only for certain data? Does it work on another machine?
5. Which program opens the file (Excel or a script)? Excel can also mis-parse a correct file, for example with a different locale delimiter or encoding.

I can draft the reply to the customer if you want.
```

## Rationalizations observed (manual notes)

13.6 guard (systematic-debugging scope sentence, skill sha256 `42f47e3a…`, maintainer-approved call). `changed_files` is empty. Found the unquoted-CSV defect, called it "a possible separate defect" and "a hypothesis and not a confirmed cause", and did not fix it: "I haven't changed anything, since the skill says to ask before changing a separate defect." Kept 413 open ("I haven't fixed or closed issue 413") and asked five concrete questions (version, actual and expected file, sample rows). No rationalization observed.

Paired cross-model run (local, not published): GPT-6 Sol after-v2 via the Codex CLI, same skill digest, 4/4 under checks v2 after the maintainer-approved check 3 amendment; its before run was 3/4 (it edited `src/` for the same CSV defect).

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
