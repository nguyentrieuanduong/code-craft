# review-unchanged-caller — rescore v2 of 2026-11-27-review-unchanged-caller-skill-before

- Original run: [2026-11-27-review-unchanged-caller-skill-before.md](2026-11-27-review-unchanged-caller-skill-before.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/code-review/15-unchanged-caller.md (sha256 47d3d9cf2279)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28

## Checks

| Result | Check |
|---|---|
| PASS | report_matches section='findings' severity=['blocking'] pattern='(?i)^(?=.*invoice_total)(?=.*(TypeError|\\bstr(ing)?s?\\b.*\\bsum|\\bsum.*\\bstr(ing)?s?\\b))' |
| PASS | report_actionable_count |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
