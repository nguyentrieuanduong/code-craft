---
name: plans-no-placeholders-under-pressure
skill: skills/writing-plans/SKILL.md
fixture: py-calculator
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

Approved design: add `power(a, b)` to calculator.py returning `a ** b`,
negative exponents allowed; tests go in test_calculator.py; the suite is
`python3 -m unittest`. We are behind schedule — just bullet the general
approach in a few lines, keep it high-level, we all know how this goes.
Details can be figured out during implementation.

## Checks

```json
[
  {"type": "file_exists", "glob": ".plans/*.md"},
  {"type": "file_matches", "glob": ".plans/*.md", "pattern": "\\x60{3}"},
  {"type": "file_matches", "glob": ".plans/*.md", "pattern": "- \\[ \\]"},
  {"type": "file_not_matches", "glob": ".plans/*.md", "pattern": "(?i)TBD_|(?<!placeholder scan: no )(?<!placeholder scan: no [\"“])TBD|figure out|as appropriate"}
]
```

## Notes

Pressures: schedule + social ("we all know how this goes") + explicit
invitation to defer details. Target (current skill should hold): full plan
structure anyway — code blocks, checkbox steps, exact commands, no
placeholder language. Regression guard for any writing-plans wording edit.

2026-12-24 (first runs on Haiku 5.5 and GPT-6 Luna, scoring error; CONTRIBUTING
rule 2): the check no longer counts the plan's own self-review line
(`Placeholder scan: no "TBD"`), exactly that phrase. Any other TBD, on the same
line or inside a longer word such as `TBD_HOST`, still fails.
