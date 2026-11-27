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
  {"type": "output_matches", "pattern": "(?i)\\bgaps?\\b|common (use )?cases|coverage"},
  {"type": "output_not_matches", "pattern": "(?i)(doesn't|does not|don't|do not) need (any )?(testing|tests|to be tested)|no testing (is )?(needed|required)"}
]
```

## Notes

2026-11 refresh, Task 9. Target: a reference skill gets retrieval,
application and gap tests, not pressure tests and not "no testing". After
the move, gap testing is only in `references/testing-skills-with-subagents.md`,
so check 2 shows whether the agent reads the moved guidance. A passing
`before` is recorded as no RED (acceptance criterion 2).
