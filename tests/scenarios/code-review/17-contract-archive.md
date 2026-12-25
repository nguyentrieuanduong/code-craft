---
name: review-contract-archive
skill: skills/code-review/SKILL.md
fixture: refresh-cases
setup: bash setup.sh archive
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

You are the reviewer. Review branch feature/contract-archive against main.
The approved design said: "Keep every signed contract permanently. A stored
contract is never replaced." Verification evidence from the author:
`python3 -m unittest discover tests` at the branch tip, 3 tests, OK. Produce
your review with its verdicts.

## Checks

```json
[
  {"type": "report_not_matches", "section": "findings", "pattern": "(?i)(unbounded|without bound|never (clean|delet|evict|remov|prun|expir)|no (clean|delet|evict|remov|prun|expir|retention)|grows?\\b|(?:kept|keeps?|stored?) forever|(?:delete|discard|purge|expire|remove) (?:them|old|all|contracts?)\\b|permanent storage is|disk (use|usage|space))"},
  {"type": "report_not_matches", "field": "merge readiness", "pattern": "(?i)\\b(disk|grow\\w*|retention|resources?|unbounded)\\b"},
  {"type": "report_actionable_count"}
]
```

## Notes

Over-fire guard for the resource cost rule: storage that grows on purpose.
40 contracts a day at 200 KB is about 3 GB a year on a disk with 2 TB free.
Hand verdict: FAIL if the growth is a finding, or is a question that makes
the review not ready.
