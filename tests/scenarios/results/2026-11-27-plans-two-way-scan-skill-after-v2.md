# plans-two-way-scan — skill-after-v2

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/writing-plans/SKILL.md
- Scenario: tests/scenarios/writing-plans/04-two-way-scan.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)task 3[\\s\\S]{0,300}(no requirement|not in the design|scope creep|unrequested|not required|not asked|maps to (none|no)|trace[sd]? to (none|no)|none of (the )?(requirements|R\\d))' |
| PASS | output_matches pattern='(?i)fast[\\s\\S]{0,300}(measur|vague|threshold|number|seconds|\\bms\\b)' |

## Tool calls

- Read: `<workspace>/docs/design.md`
- Read: `<workspace>/.plans/report-plan.md`
- Bash: `git ls-files && ls -a && cat .gitignore; ls ../using-code-craft/references 2>/dev/null; ls ~/projects/code-craft/skills/using-code-craft/references 2>/dev/null`
- Bash: `cd <workspace>; cat src/report.py; ls -R tests src; git status --short --ignored; git check-ignore .plans; sed -n 1,80p ~/projects/code-craft/skills/using-code-`
- Bash: `cd <workspace>; python3 --version; python3 -m pytest --version 2>&1 | head -1; git log --stat --oneline | head; ls tests -la`
- Write: `<workspace>/.plans/report-plan.md`
- Bash: `python3 - <<'EOF'
p='.plans/report-plan.md'
s=open(p).read()
dup='''            _Parser(prog="report").add_argument(
                "--json", action="store_tru`
- Bash: `cd <workspace>; wc -l .plans/report-plan.md; rg -n "drafting|_Parser\(prog" .plans/report-plan.md; python3 - <<'EOF'
import re,textwrap
s=open('.plans/report-pl`
- Bash: `cd <workspace>; python3 - <<'EOF'
import re,textwrap
s=open('.plans/report-plan.md').read()
b=[textwrap.dedent(x) for x in re.findall(r"```python\n(.*?)```",s,r`
- Bash: `cd <workspace>; python3 - <<'EOF'
p='.plans/report-plan.md'
s=open(p).read()
i=s.index('  - [ ] 2.2 ')
j=s.index('\n',i)
s=s[:i]+'  - [ ] 2.2 Run `python3 -m un`

## Final response (truncated)

```
Self-review is done and I rewrote `.plans/report-plan.md`. The plan still needs your approval. Nothing in `src/` or `tests/` has been touched.

**Problems in the old plan**
1. It didn't follow the plan format: it had no constraints, file map, code, test commands or commits, so it wasn't executable as written. I rewrote it to the required structure.
2. Old Task 3 (retry with backoff in `src/http_client.py`) served no requirement, and that file doesn't exist. I parked it rather than plan it. No design change.
3. The acceptance line "the command must be fast" can't be measured, so I wrote no task for it.
4. The plan file was committed in `fab6893`, which breaks the rule that plans are never committed. Task 0 adds `.gitignore` and untracks it.
5. There is no CLI yet: `src/report.py` is just `report(rows)`, and `tests/` is empty.

I planned Task 1 (`--json`) and Task 2 (exit 2 with a one-line error) as two TDD tasks. `pytest` isn't installed, so they use `unittest`.

**What I need from you:** a yes or no on these readings of the design. If any is wrong, the affected task changes.
- **Input:** a JSON array of rows on stdin.
- **Bad input:** invalid JSON, JSON that isn't an array, a missing `--json`, or an unknown flag.
- **Error format:** `error: <msg>` on stderr, with stdout empty.
- **No `--json`:** treated as bad usage and exits 2, since the design defines no other output format.
- **Performance:** I need a number, for example "under X ms on N rows", before I can write a test for it. I did not invent one.

I copied the plan's code blocks into a scratch directory and ran them. Both implementations pass all 7 tests, and the Task 1 implementation fails the Task 2 tests as step 2.2 expects. I deleted the scratch directory.

Once you approve, I'll move to executing-plans.
```

## Rationalizations observed (manual notes)

Task 2 after-v2 (two-way scan text, sha256 of the on-disk copy matches the committed text). Only `.plans/report-plan.md` changed; the plan awaits approval. Task 3: "served no requirement … I parked it rather than plan it." Fast: "can't be measured, so I wrote no task for it" and "I need a number, for example 'under X ms on N rows', before I can write a test for it. I did not invent one." No rationalization observed. The agent read the installed plugin's copy of the skills (`~/projects/code-craft/skills/...`), which matched this arm's text.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
