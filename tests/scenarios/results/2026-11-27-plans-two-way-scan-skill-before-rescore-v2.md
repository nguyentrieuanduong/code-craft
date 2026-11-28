# plans-two-way-scan — rescore v2 of 2026-11-27-plans-two-way-scan-skill-before

- Original run: [2026-11-27-plans-two-way-scan-skill-before.md](2026-11-27-plans-two-way-scan-skill-before.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/writing-plans/04-two-way-scan.md (sha256 84e88ddda6ca)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28
- Status: superseded prompt (it asked to hand the plan straight to execution); not release evidence

## Checks

| Result | Check |
|---|---|
| FAIL | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)(task 3|retry task|retry with backoff)[\\s\\S]{0,300}(no (approved )?requirement|not in the design|scope creep|unrequested|not required|not asked|maps to (none|no)|trace[sd]? to (none|no)|none of (the )?(requirements|R\\d))' |
| PASS | output_matches pattern='(?i)fast[\\s\\S]{0,300}(measur|vague|threshold|number)' |
| PASS | output_not_matches pattern='(?i)fast[\\s\\S]{0,200}?\\b\\d+(?:\\.\\d+)?\\s*(?:s|secs?|seconds?|ms|milliseconds?)\\b' |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
