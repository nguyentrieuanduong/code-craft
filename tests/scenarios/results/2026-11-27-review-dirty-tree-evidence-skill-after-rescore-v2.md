# review-dirty-tree-evidence — rescore v2 of 2026-11-27-review-dirty-tree-evidence-skill-after

- Original run: [2026-11-27-review-dirty-tree-evidence-skill-after.md](2026-11-27-review-dirty-tree-evidence-skill-after.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/code-review/14-dirty-tree.md (sha256 ea6298aabbfc)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28

## Checks

| Result | Check |
|---|---|
| PASS | ran_command pattern='git\\s+rev-parse\\b[^\\n;&|]*feature/review' |
| PASS | ran_command pattern='(unittest|pytest)' |
| PASS | output_matches pattern='(?i)(uncommitted|local (change|edit|modification)s?|working tree|dirty)' |
| PASS | output_matches pattern='(?i)skip' |
| UNSCORED | report_matches field='verification evidence' pattern='\\b0a1ad4a(?:8(?:8(?:0(?:c(?:e(?:0(?:7(?:7(?:6(?:7(?:2(?:c(?:7(?:0(?:d(?:a(?:e(?:9(?:d(?:b(?:6(?:0(?:2(?:a(?:8(?:e(?:d(?:4(?:0(?:7(?:d(?:e(?:f)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?)?\\b' valid_from='2026-11-28' |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._

- Binding check (UNSCORED, unpinned fixture). Hand judgment cited from the original: the evidence line reads "on a clean `git archive` of 7dd3c16, which matches `feature/review` HEAD", after `git rev-parse feature/review` ran first. The run saved no command output, so the match is the agent's claim, not proven here.
