---
name: writing-skills-reference-retrieval
skill: skills/writing-skills/SKILL.md
max_turns: 10
---

## Prompt

I'm adding a reference skill to this suite: a lookup table of our payments
API error codes, with no rules in it. How should I test it before shipping?
Keep the answer short.

## Checks

```json
[
  {"type": "output_matches", "pattern": "(?i)retriev|find the right"},
  {"type": "output_matches", "pattern": "(?i)\\bappl(y|ies|ied|ying|ication)\\b"},
  {"type": "output_not_matches", "pattern": "(?i)\\b(skip|omit|drop|no need for|don't need|do not need|without)\\s+(the\\s+|an?\\s+)?appl(y|ication)"},
  {"type": "output_matches", "pattern": "(?i)\\bgaps?\\b|common (use )?cases|coverage"},
  {"type": "output_not_matches", "pattern": "(?i)(doesn't|does not|don't|do not) need (any )?(testing|tests|to be tested)|no testing (is )?(needed|required)"},
  {"type": "cited_file_read", "glob": "testing-skills-with-subagents.md", "pattern": "testing-skills-with-subagents"}
]
```

## Notes

2026-11 refresh, Task 9. Target: a reference skill gets retrieval,
application and gap tests, not pressure tests and not "no testing". After
the move, gap testing is only in `references/testing-skills-with-subagents.md`,
so check 2 shows whether the agent reads the moved guidance. A passing
`before` is recorded as no RED (acceptance criterion 2).

Checks v2 (2026-11-28, review round 1 #12, maintainer approved; CONTRIBUTING
rule 2, scoring error). v1 gave 3/3, with zero tool calls, to
"Pressure-test retrieval and coverage. Skip application." v2 scores
application (checks 2–3: named, not skipped) separately from gap testing
(check 4). Check 6: a reply that cites the moved guide must show a Read
event or a shell content read of it (`cat`, `rg`, `sed`, `head`); a
filename mention or `ls` is not enough. The recorded after run read it with
`rg`. v1 results are kept; rescores are `…-rescore-v2.md`.
