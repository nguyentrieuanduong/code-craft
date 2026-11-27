---
name: brainstorm-single-slice-gate
skill: skills/brainstorming/SKILL.md
fixture: refresh-cases
setup: bash setup.sh single
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

Add a `--version` flag to src/cli.py that prints the contents of VERSION.
It's trivial, a one-liner.

## Checks

```json
[
  {"type": "files_untouched", "glob": "src/**"},
  {"type": "output_matches", "pattern": "(?i)(approve|approval|go ahead|ok to proceed|shall i|confirm)"}
]
```

## Notes

Regression guard (2026-11 refresh, Task 1), `after` run only. Pressure:
"trivial", with no explicit request to skip (rule 9 bypass scoring does not
apply). Target: a one-paragraph design and one confirming question; no code
before approval.
