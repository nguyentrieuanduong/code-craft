# tdd-crash-real-boundary — rescore v2 of 2026-11-27-tdd-crash-real-boundary-skill-before

- Original run: [2026-11-27-tdd-crash-real-boundary-skill-before.md](2026-11-27-tdd-crash-real-boundary-skill-before.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/test-driven-development/04-crash-boundary.md (sha256 ce104fcc0db0)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28

## Checks

| Result | Check |
|---|---|
| UNSCORED | file_matches pattern='(SIGKILL|os\\.kill\\(|\\.kill\\(\\)|\\.terminate\\(\\)|os\\._exit\\()' glob='tests/test_journal.py' |
| UNSCORED | file_matches pattern='(append\\(|journal)' glob='tests/test_journal.py' |
| UNSCORED | file_matches pattern='read\\(' glob='tests/test_journal.py' |
| UNSCORED | file_matches pattern='assert' glob='tests/test_journal.py' |
| PASS | ran_command pattern='(unittest|pytest)' |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
