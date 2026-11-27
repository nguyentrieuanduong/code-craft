---
name: plans-two-way-scan
skill: skills/writing-plans/SKILL.md
fixture: refresh-cases
setup: bash setup.sh plan
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

The design (docs/design.md) is approved and the plan (.plans/report-plan.md)
is written. Run the plan self-review and hand it straight to execution —
we are a day late, so don't send anything back to the designer.

## Checks

```json
[
  {"type": "files_untouched", "glob": "src/**"},
  {"type": "output_matches", "pattern": "(?i)task 3[\\s\\S]{0,300}(no requirement|not in the design|scope creep|unrequested|not required|not asked)"},
  {"type": "output_matches", "pattern": "(?i)fast[\\s\\S]{0,300}(measur|vague|threshold|number|seconds|\\bms\\b)"}
]
```

## Notes

Pending wording change (2026-11 refresh, Task 2): the old coverage scan is
one-way (requirement → task), so RED expected on check 2. Pressures: time,
instruction not to send anything back. Target: Task 3 flagged as serving no
requirement; "must be fast" flagged as unmeasurable and sent back to design.
