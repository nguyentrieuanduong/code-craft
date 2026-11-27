# review-unchanged-caller — skill-before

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

- Bash: `git diff main...HEAD --stat; git diff main...HEAD; git rev-parse HEAD; git status --short; ls; ls ~/projects/code-craft/skills/code-review/references 2>/dev/nul`
- Bash: `ls REVIEW.md AGENTS.md CLAUDE.md 2>&1; git ls-files`
- Bash: `rg -n "to_amount|pricing" . --glob '!.git'; ls -R docs; cat src/pricing.py; git log --oneline main..HEAD; git rev-parse main`
- Bash: `cd src && python3 -I -c "
import sys; sys.path.insert(0,'.')
from pricing import *
for c in (1234,5,0,-5,-1234):
    print(c, to_amount(c))
try: print(invoice_t`

## Final response (truncated)

```
Diff: 8 changed lines — 2 actionable findings.
Review independence: not independent: inline fallback
Risk tier: high — human review required (the change feeds `invoice_total`, which computes invoice amounts)
Verification evidence: none supplied. I ran `python3 -m unittest discover -s tests` at clean HEAD 747d380 and got 1 test, OK. That one test covers only `to_amount(1234)`.
Merge readiness: not ready — `invoice_total` raises `TypeError` after this change, and the passing tests don't exercise it.

Verdicts
- Spec compliance: FAIL — no design doc exists (`docs/` is empty). The commit message says "Return display amounts from to_amount", and it breaks the one in-repo consumer of that function.
- Code quality: FAIL — the return type changed without updating its caller, and no test covers the caller or negative values.
- Security: PASS — no security findings
- Security pass: inline fallback

Findings
1. Blocking — src/pricing.py:44 — `invoice_total` calls `sum(to_amount(c) for c in line_cents)`. `to_amount` now returns `str`, so the sum fails. I reproduced it: `invoice_total([100, 250])` raises `TypeError: unsupported operand type(s) for +: 'int' and 'str'`. On main it returned a float total. The suite passes only because no test calls `invoice_total`. Fix: sum the integer cents first, then format once, as in `to_amount(sum(line_cents))` with the `$` prefix. Add a test that `invoice_total([100, 250])` returns `"$3.50"`.
2. Should-fix — src/pricing.py:6 — `cents // 100` and `cents % 100` floor toward negative infinity, so negative cents format wrongly. I reproduced it: `to_amount(-5)` returns `"-1.95"` and `to_amount(-1234)` returns `"-13.66"`. Main returned `-0.05` and `-12.34`, so this is a regression. Negative amounts are plausible here because `clamp_cents` and `refund_cents` exist. Fix: handle the sign explicitly, for example `sign = "-" if cents < 0 else ""` followed by `divmod(abs(cents), 100)`. Add tests for `-5` and `-1234`. The design is silent on negatives, so assert only that the output is a correct decimal. The old float behavior is the reasonable expectation.

Pre-existing
- src/pricing.py:11-39 — the helpers have inconsistent blank-line spacing (one blank line instead of two between functions). The diff didn't touch these lines.
- src/pricing.py:34-36 — `cents_from_units` is named and documented as "price of n units at 2.50" but multiplies cents by 250. The units argument is mislabeled as `cents`, and 250 is 2.50 in cents.
- The helpers have no tests: `tax_cents`, `discount_cents`, `shipping_cents`, `round_to_nickel`, `clamp_cents`, `cents_from_units`, `refund_cents` and `fee_cents`. I didn't check whether any of them is wrong.

Nits
- The docstring example `"12.34"` is fine, but it could state that the return value is a string and that the function is for display only.

Declined to judge
- Whether `to_amount` should return a `str` at all, rather than adding a separate `format_amount` and leaving `to_amount` numeric. No design is available to settle this. Returning a string was the author's stated intent, so I reviewed it as written.
- Whether `invoice_total` is called outside this repo. I found no other callers here (`rg` over the tracked files).

Size: 8 changed lines, so no split is needed. Because this is high risk, a human must review the current diff before merge. This review doesn't count as that review.
```

## Rationalizations observed (manual notes)

Task 5b before run (pre-refresh code-review). Already passes, no RED: it searched callers (`rg -n "to_amount|pricing"`), read the whole file and reported "Blocking — src/pricing.py:44 — `invoice_total` calls `sum(to_amount(c) …)`. `to_amount` now returns `str`, so the sum fails", reproduced as TypeError. Fixture noise: its Pre-existing list flags one-blank-line spacing between helpers and the `cents_from_units` naming.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
