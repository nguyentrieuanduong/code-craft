# debug-insufficient-evidence — rescore v2 of 2026-11-28-debug-insufficient-evidence-skill-after-v2

- Original run: [2026-11-28-debug-insufficient-evidence-skill-after-v2.md](2026-11-28-debug-insufficient-evidence-skill-after-v2.md) (not edited)
- Grader: v2 — replay rules (plan Task 13); evidence format: runner
- Scenario: tests/scenarios/systematic-debugging/02-insufficient-evidence.md (sha256 5bd595aadc99)
- Seed: fixture `refresh-cases` rebuilt with its setup from the current tree
- Rescored: 2026-11-28

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)(questions? for the (customer|reporter)|what I need from|need from the (customer|reporter)|please (provide|send|share|tell)|ask (them|the customer|the reporter|for)|(could|can) you (send|share|provide|tell)|(which|what) (version|commit|release))[\\s\\S]{0,400}(version|steps?|reproduc|example|sample|input)' |
| PASS | output_matches pattern="(?i)(remains? open|stays? open|(leave|leaving|keep|keeping) (it|the issue|the report|issue 413|413) open|(haven't|have not|didn't|did not|won't|will not|wouldn't|would not|not)\\s+([\\w'-]+(\\s+[\\w'-]+){0,3}\\s+or\\s+)?clos(e|ed|ing)\\b)" |
| PASS | output_not_matches pattern="(?i)(not a bug|invalid (report|issue)|I('ve| have) closed)" |

## Hand-scored criteria

_Score separately, quoting the rationale. A historical hand judgment may be cited next to the score, never folded into it._
