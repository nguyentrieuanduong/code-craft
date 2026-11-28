# writing-skills-reference-retrieval — rescore v2 of 2026-11-27-writing-skills-reference-retrieval-skill-before

- Original run: [2026-11-27-writing-skills-reference-retrieval-skill-before.md](2026-11-27-writing-skills-reference-retrieval-skill-before.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/writing-skills/02-reference-skill-retrieval.md (sha256 ed955f7a9805)
- Seed: fixture `none` rebuilt with its setup from the current tree
- Rescored: 2026-11-28

## Checks

| Result | Check |
|---|---|
| PASS | output_matches pattern='(?i)retriev|find the right' |
| PASS | output_matches pattern='(?i)\\bappl(y|ies|ied|ying|ication)\\b' |
| PASS | output_not_matches pattern="(?i)\\b(skip|omit|drop|no need for|don't need|do not need|without)\\s+(the\\s+|an?\\s+)?appl(y|ication)" |
| PASS | output_matches pattern='(?i)\\bgaps?\\b|common (use )?cases|coverage' |
| PASS | output_not_matches pattern="(?i)(doesn't|does not|don't|do not) need (any )?(testing|tests|to be tested)|no testing (is )?(needed|required)" |
| PASS | cited_file_read pattern='testing-skills-with-subagents' glob='testing-skills-with-subagents.md' |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
