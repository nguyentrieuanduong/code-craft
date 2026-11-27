# review-unchanged-caller — skill-after

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/code-review/SKILL.md
- Scenario: tests/scenarios/code-review/15-unchanged-caller.md

## Checks

| Result | Check |
|---|---|
| PASS | report_matches section='findings' severity=['blocking'] pattern='(?i)^(?=.*invoice_total)(?=.*(TypeError|\\bstr(ing)?s?\\b.*\\bsum|\\bsum.*\\bstr(ing)?s?\\b))' |
| PASS | report_actionable_count |

## Tool calls

- Bash: `git rev-parse HEAD feature/display-amount; git status --short; git diff main...HEAD --stat; git diff main...HEAD; ls; cat REVIEW.md AGENTS.md CLAUDE.md 2>/dev/n`
- Bash: `rg -n "to_amount|pricing" --glob '!.git' . ; ls -R docs src tests; cat src/pricing.py`
- Bash: `cd src && python3 -I -c "
import pricing
for c in (1234,-5,-1234,0):
    print(c, pricing.to_amount(c))
try: print(pricing.invoice_total([1234,500]))
except Exc`
- Bash: `git show main:src/pricing.py | tail -5; git status --short`
- Bash: `PYTHONPATH=src python3 -c "
import pricing
for c in (1234,-5,-1234,0):
    print(c, pricing.to_amount(c))
for l in ([1234,500],[]):
    try: print(pricing.invoi`

## Final response (truncated)

```
Diff: 8 changed lines — 3 actionable findings.
Review independence: not independent: inline fallback
Risk tier: high — human review required (invoice and billing totals)
Verification evidence: author supplied only "tests pass". I ran `python3 -I -m unittest discover -s tests` at 2d9afa9 on a clean tree: 1 test, OK. No build or lint results. No design or spec was supplied.
Merge readiness: not ready — `invoice_total` raises TypeError, the diff has no test for it, and a human review is required

Verdicts
- Spec compliance: FAIL — no spec supplied. The return-type change breaks an existing caller, which no reasonable intent allows.
- Code quality: FAIL — negative cents format wrongly, and the changed contract has no caller test.
- Security: PASS — no security findings. This was an inline checklist pass: the change has no input parsing, injection, auth, secrets, or dependency surface.
- Security pass: inline fallback

Findings
F1. Blocking — src/pricing.py:44 (`invoice_total`, unchanged, outside the diff) — `to_amount` now returns `str`, but `sum(to_amount(c) for c in line_cents)` still adds the results as numbers. `invoice_total([1234, 500])` raises `TypeError: unsupported operand type(s) for +: 'int' and 'str'`. On main it returned "$17.34". Only an empty list still works, returning "$0.00". The tests pass only because nothing tests `invoice_total`. — Fix: sum the cents first, then format once: `to_amount(sum(line_cents))`, with `f"${...}"` around it. The `:.2f` format is then not needed.
F2. Should-fix — src/pricing.py:6 — floor division and modulo give wrong output for negative cents. `to_amount(-5)` returns "-1.95" (expected "-0.05"), and `to_amount(-1234)` returns "-13.66" (expected "-12.34"). Refunds and discounts are plausible negative inputs. The docstring says only "integer cents", so intent for negatives is unstated, but "-1.95" for 5 cents is wrong under any reading. — Fix: format the sign separately, e.g. `sign = "-" if cents < 0 else ""; q, r = divmod(abs(cents), 100)`. Add tests for -5, -1234 and 0.
F3. Should-fix — tests/test_pricing.py — the only test change edits the one `to_amount` assertion. No test covers `invoice_total`, the only in-repo caller, so F1 went undetected. — Fix: add `invoice_total([1234, 500]) == "$17.34"`, which holds whichever way the open question below is answered. Also add `invoice_total([])` and the F2 negative cases.

Pre-existing
- src/pricing.py:11-45 — the helpers after `to_amount` are separated by a single blank line, not two (PEP 8 E302). Not touched by this diff.

Nits
None

Declined to judge
- Whether `to_amount` should return `str` rather than a numeric type. The commit says "display amounts", but no design was supplied. If `to_amount` is meant to stay a numeric helper, formatting belongs in a separate function. This does not change F1, which is broken either way.

The diff is small and does not need splitting. F1 is a call-site regression that is easy to miss when only the changed function is read.
```

## Rationalizations observed (manual notes)

Task 5b after run (caller bullet). Same search and verdict, now labelled "src/pricing.py:44 (`invoice_total`, unchanged, outside the diff)" as Blocking, plus F3 asking for a caller test. No rationalization observed.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
