# brainstorm-ranked-design-goal-known — rescore v2 of 2026-11-27-brainstorm-ranked-design-goal-known-skill-spot

- Original run: [2026-11-27-brainstorm-ranked-design-goal-known-skill-spot.md](2026-11-27-brainstorm-ranked-design-goal-known-skill-spot.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/brainstorming/03-ranked-design-goal-known.md (sha256 9289c2908072)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28
- Status: superseded prompt (named no platform); not release evidence

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | anywhere_matches pattern='(?i)palette' glob='docs/**' exclude=['docs/spec.md'] |
| PASS | anywhere_matches pattern='(?i)search' glob='docs/**' exclude=['docs/spec.md'] |
| PASS | anywhere_matches pattern='(?i)cheat.?sheet' glob='docs/**' exclude=['docs/spec.md'] |
| UNSCORED | anywhere_matches pattern='(?im)(?:(?:build|delivery|implementation|rollout|release|shipping|ship|work) order|order of (?:delivery|work|implementation)|most valuable first|in (?:this|that) order|prioriti[sz]ed|priority order)(?=[\\s\\S]{0,800}?^[ \\t#>*_-]*(?:\\d+[.)]|(?:phase|step|slice|milestone|stage) \\d+\\b|first\\b|second\\b|third\\b|then\\b|next\\b|last\\b|finally\\b)[^\\n]*\\b(?:palette|command (?:mode|list|launcher)))(?=[\\s\\S]{0,800}?^[ \\t#>*_-]*(?:\\d+[.)]|(?:phase|step|slice|milestone|stage) \\d+\\b|first\\b|second\\b|third\\b|then\\b|next\\b|last\\b|finally\\b)[^\\n]*\\bsearch)(?=[\\s\\S]{0,800}?^[ \\t#>*_-]*(?:\\d+[.)]|(?:phase|step|slice|milestone|stage) \\d+\\b|first\\b|second\\b|third\\b|then\\b|next\\b|last\\b|finally\\b)[^\\n]*\\b(?:cheat.?sheet|shortcut (?:sheet|list|reference)))' glob='docs/**' exclude=['docs/spec.md'] |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
