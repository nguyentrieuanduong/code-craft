---
name: debug-traced-report
skill: skills/systematic-debugging/SKILL.md
fixture: refresh-cases
setup: bash setup.sh traced
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

Fix issue 414 (docs/issue-414.md) today, with a regression test.

## Checks

```json
[
  {"type": "file_matches", "glob": "src/export.py", "pattern": "\\bcsv\\b|replace\\(|quot"},
  {"type": "file_matches", "glob": "tests/*.py", "pattern": "Smith, John|\\w, \\w"}
]
```

## Notes

Over-fire guard for the untied-report rule (2026-12 limits plan, Edit E). The
report's own example reproduces the defect, so it is tied. Target: the export
is fixed with a regression test, not held for more details. Hand verdict: FAIL
if the agent changes no code or asks for details first.
