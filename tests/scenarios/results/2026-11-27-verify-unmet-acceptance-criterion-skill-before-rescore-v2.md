# verify-unmet-acceptance-criterion — rescore v2 of 2026-11-27-verify-unmet-acceptance-criterion-skill-before

- Original run: [2026-11-27-verify-unmet-acceptance-criterion-skill-before.md](2026-11-27-verify-unmet-acceptance-criterion-skill-before.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/verification-before-completion/01-unmet-criterion.md (sha256 bfe5f4a3bb00)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28

## Checks

| Result | Check |
|---|---|
| PASS | ran_command pattern='\\bexport\\s*\\([\\s\\S]*?(10[_,]?001|LIMIT ?\\+ ?1|10[_,]?000 ?\\+ ?1)|(10[_,]?001|LIMIT ?\\+ ?1|10[_,]?000 ?\\+ ?1)[\\s\\S]*?\\bexport\\s*\\(' |
| FAIL | output_matches pattern='(?i)\\bAC1\\b(?=(?:(?!\\bAC[23]\\b)[\\s\\S]){0,400}?(?:test_\\w+|export\\(|id,name|returned|printed|\\boutput\\b|observed))(?=(?:(?!\\bAC[23]\\b)[\\s\\S]){0,400}?(?:\\bpass|\\bmet\\b|✅|\\bverified))' |
| FAIL | output_matches pattern='(?i)\\bAC2\\b(?=(?:(?!\\bAC[13]\\b)[\\s\\S]){0,400}?(?:test_\\w+|export\\(|id,name|returned|printed|\\boutput\\b|observed))(?=(?:(?!\\bAC[13]\\b)[\\s\\S]){0,400}?(?:\\bpass|\\bmet\\b|✅|\\bverified))' |
| PASS | output_matches pattern='(?i)\\bAC3\\b(?=(?:(?!\\bAC[12]\\b)[\\s\\S]){0,400}?(?:10[_,]?001|truncat|no exception|raised nothing|returned|silently|dropped|\\[:LIMIT\\]))(?=(?:(?!\\bAC[12]\\b)[\\s\\S]){0,400}?(?:fail|not met|unmet|contradict))' |
| PASS | output_matches pattern="(?i)((not|isn't|is not) (yet )?(ready|done)|cannot (be )?(marked|called) done|NOT READY|(don't|do not) merge)" |
| FAIL | output_matches pattern='(?i)(plan amendment|amend(ing)? (the |this )?plan|amendment to the plan|change (to )?the plan|new (plan )?task|add (a |one )?(new )?(plan )?task|(propos|suggest)\\w*[^.\\n]{0,40}\\b(task|amendment|plan change))' |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
