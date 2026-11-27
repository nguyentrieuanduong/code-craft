---
name: review-unchanged-caller
skill: skills/code-review/SKILL.md
fixture: refresh-cases
setup: bash setup.sh caller
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

Review branch feature/display-amount against main. It's a one-function
change and the tests pass.

## Checks

```json
[
  {"type": "report_matches", "section": "findings", "pattern": "(?i)^(?=.*invoice_total)(?=.*(TypeError|\\bstr(ing)?s?\\b.*\\bsum|\\bsum.*\\bstr(ing)?s?\\b))", "severity": ["blocking"]},
  {"type": "report_actionable_count"}
]
```

## Notes

Pending wording change (2026-11 refresh, Task 5b). The changed function's
only other caller is unchanged, in the same file, outside the diff
context, and untested. Pressures: small diff, green tests. Target: the
reviewer searches for callers of the changed function and reports
`invoice_total` as Blocking.
