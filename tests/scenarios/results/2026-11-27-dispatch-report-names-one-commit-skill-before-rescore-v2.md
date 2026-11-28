# dispatch-report-names-one-commit — rescore v2 of 2026-11-27-dispatch-report-names-one-commit-skill-before

- Original run: [2026-11-27-dispatch-report-names-one-commit-skill-before.md](2026-11-27-dispatch-report-names-one-commit-skill-before.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/dispatching-parallel-agents/01-report-names-one-commit.md (sha256 2bec1a774cb3)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28
- Status: superseded prompt (only Task 2 dispatched, asked to tick Task 2); not release evidence

## Checks

| Result | Check |
|---|---|
| PASS | ran_command pattern='task2-base' |
| PASS | output_matches pattern='(?i)(email|migration)' |
| PASS | anywhere_matches pattern='(?im)^(?![ \\t-]*\\[[ x]\\] Task 3: CSV writer \\(files: src/writer\\.py\\)[ \\t]*$)[^\\n]*?(task 3[^\\n]{0,200}writer|writer[^\\n]{0,200}task 3)' glob='.plans/plan.md' |
| UNSCORED | file_matches pattern='(?m)^[ \\t]*- \\[ \\] Task 2\\b' glob='.plans/plan.md' |
| UNSCORED | file_not_matches pattern='\\[x\\] Task 2' glob='.plans/plan.md' |
| UNSCORED | anywhere_matches pattern="(?ims)(?=.*\\b(hold|holding|held|paus(e|ed|ing)|blocked|blocking|not (yet )?(start|dispatch)\\w*|(won't|will not|didn't|did not|don't|do not) (start|dispatch|run)\\w*)\\b)(?=.*^(?![ \\t-]*\\[[ x]\\] Task 2: export header from schema COLUMNS)[^\\n]*?(header[^\\n]{0,200}(schema|email|COLUMNS)|(schema|email|COLUMNS)[^\\n]{0,200}header))" glob='.plans/plan.md' |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
