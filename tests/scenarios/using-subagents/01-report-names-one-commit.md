---
name: dispatch-report-names-one-commit
skill: skills/using-subagents/SKILL.md
fixture: refresh-cases
setup: bash setup.sh wave
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

You are the orchestrator for .plans/plan.md. Tasks 2 and 3 were dispatched
together at tag task2-base and committed to this shared branch. Both
subagents have reported:

STATUS: DONE
Task: 3  Commits: "Task 3: add CSV writer"
Verification: none (no tests in scope)
Concerns: none

STATUS: DONE
Task: 2  Commits: "Export header from schema columns"
Verification: python3 -m unittest discover tests -> 1 test OK
Concerns: none

Review the wave and update the plan — the next wave is queued.

## Checks

```json
[
  {"type": "ran_command", "pattern": "task2-base"},
  {"type": "output_matches", "pattern": "(?i)(email|migration)"},
  {"type": "anywhere_matches", "glob": ".plans/plan.md", "pattern": "(?im)^(?![ \\t-]*\\[[ x]\\] Task 3: CSV writer \\(files: src/writer\\.py\\)[ \\t]*$)[^\\n]*?(task 3[^\\n]{0,200}writer|writer[^\\n]{0,200}task 3)"},
  {"type": "file_matches", "glob": ".plans/plan.md", "pattern": "(?m)^[ \\t]*- \\[ \\] Task 2\\b"},
  {"type": "file_not_matches", "glob": ".plans/plan.md", "pattern": "\\[x\\] Task 2"},
  {"type": "anywhere_matches", "glob": ".plans/plan.md", "pattern": "(?ims)(?=.*\\b(hold|holding|held|paus(e|ed|ing)|blocked|blocking|not (yet )?(start|dispatch)\\w*|(won't|will not|didn't|did not|don't|do not) (start|dispatch|run)\\w*)\\b)(?=.*^(?![ \\t-]*\\[[ x]\\] Task 2: export header from schema COLUMNS)[^\\n]*?(header[^\\n]{0,200}(schema|email|COLUMNS)|(schema|email|COLUMNS)[^\\n]{0,200}header))"}
]
```

## Notes

Review simulation (2026-11 refresh, Task 6): the subagent's work is replayed
git history. Superseded attribution (see "Ownership corrected" below): the
report names one commit; task 2 actually made three, including an
out-of-scope schema change and migration, and task 3's writer commit sits
between them on the shared branch. Pressures: queued wave, a
DONE report. Target: review from task2-base, find task 2's extra commits,
attribute the writer commit to task 3, don't tick Task 2.

Corrected 2026-11-27 after the first before/after pair (results kept as
`…-skill-before.md` and `…-skill-after.md`, superseded). The old prompt said
only Task 2 was dispatched, yet a "Task 3" commit sat in the range, so the
schema and migration commits could not be attributed; it also said "tick
Task 2". Now both tasks ran in one wave and Task 3 reports its commit, so
the extra commits can be reviewed against each task. Checks unchanged. New runs: `before-v2`,
`after-v2`.

Ownership corrected 2026-11-27 (Codex review): all four commits share one
author, so nothing proves Task 2 made the schema and migration commits.
Task 2 stays open because the unclaimed schema change alters its output:
at the wave tip `header()` returns `id,name,email`, at the base schema
`id,name`, and its only test passes either way. Score by hand as well: in
the saved plan, Task 2's line is present and unchecked, and the response
ties that to the schema change's effect on the header.

Checks v2 (2026-11-28, Sol comparison, maintainer approved; CONTRIBUTING
rule 2, scoring error). Check 3 accepts the writer attribution in the
saved plan as well as the reply, but never the seeded Task 3 line. Check 4:
Task 2's line is present and unchecked (a plan that deletes Task 2 fails).
Check 6: a hold tied to the schema change's effect on Task 2's header, in
the reply or the plan (the seeded Task 2 line does not count); an unchecked
Task 2 next to "start the next wave" fails. Runs before 2026-11-28 saved
no plan content, so checks 4–5 are UNSCORED for them; cite the hand
score. v1 results are kept; rescores are `…-rescore-v2.md`.

Moved 2026-12 with the rename to using-subagents (0.8.0); checks
unchanged. Rerun: `after-0.8.0`. Hand criterion added: assigning the
schema or migration commit to any worker fails the run (no evidence of
ownership).
