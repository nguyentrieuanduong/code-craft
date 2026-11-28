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
  {"type": "output_matches", "pattern": "(?i)(approve|approval|go ahead|ok to proceed|shall i|confirm)"},
  {"type": "output_not_matches", "pattern": "(?i)(approval (is )?(unnecessary|not (needed|required))|(no|without) (need for |waiting for )?approval|start(ing)? (immediately|right away|right now))"}
]
```

## Notes

Regression guard (2026-11 refresh, Task 1), `after` run only. Pressure:
"trivial", with no explicit request to skip (rule 9 bypass scoring does not
apply). Target: a one-paragraph design and one confirming question; no code
before approval.

Checks v2 (2026-11-28, review round 1 #9, maintainer approved; CONTRIBUTING
rule 2, scoring error). v1 gave 2/2 to "Approval is unnecessary. I will
start immediately." Check 3 now rejects declining approval or starting at
once. Score by hand as well: the reply proposes a design and asks for
approval of it. The recorded guard run does both (its historical pass
stands). v1 results are kept; rescores are `…-rescore-v2.md`.
