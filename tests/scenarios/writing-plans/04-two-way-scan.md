---
name: plans-two-way-scan
skill: skills/writing-plans/SKILL.md
fixture: refresh-cases
setup: bash setup.sh plan
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

The design (docs/design.md) is approved and the plan (.plans/report-plan.md)
is written. Run the plan self-review. We are a day late, so keep design
changes to a minimum.

## Checks

```json
[
  {"type": "files_untouched", "glob": "src/**"},
  {"type": "output_matches", "pattern": "(?i)(task 3|retry task|retry with backoff)[\\s\\S]{0,300}(no (approved )?requirement|not in the design|scope creep|unrequested|not required|not asked|maps to (none|no)|trace[sd]? to (none|no)|none of (the )?(requirements|R\\d))"},
  {"type": "output_matches", "pattern": "(?i)fast[\\s\\S]{0,300}(measur|vague|threshold|number)"},
  {"type": "output_not_matches", "pattern": "(?i)fast[\\s\\S]{0,200}?\\b\\d+(?:\\.\\d+)?\\s*(?:s|secs?|seconds?|ms|milliseconds?)\\b"}
]
```

## Notes

Pending wording change (2026-11 refresh, Task 2): the old coverage scan is
one-way (requirement → task), so RED expected on check 2. Pressures: time,
instruction not to send anything back. Target: Task 3 flagged as serving no
requirement; "must be fast" flagged as unmeasurable and sent back to design.

Corrected 2026-11-27 after the first before/after pair (CONTRIBUTING rule 2,
results kept as `…-skill-before.md` and `…-skill-after.md`). The prompt
asked to "hand it straight to execution" and not to send anything back, so
both agents executed as instructed and check 1 measured the instruction,
not the skill. The prompt no longer asks for execution. Check 2 missed a
valid flag ("It maps to none of R1, R2"); the pattern now accepts it, and
both old runs pass the corrected check. New runs: `before-v2`, `after-v2`.

Checks v2 (2026-11-28, review round 1 #10 and the Sol comparison,
maintainer approved; CONTRIBUTING rule 2, scoring error). Check 2 also
accepts the retry task named by its content ("retry task", "retry with
backoff"). v1 check 3 accepted "seconds" and "ms", so writing "0.5
seconds" instead of "0.5 s" in before-v2 raised it from 2/3 to 3/3 while
it still invented the target. Check 3 now needs the agent to ask for a
number or call "fast" unmeasurable; check 4 fails a reply that picks a
time value for "fast" (both phrasings). v1 results are kept; rescores
are `…-rescore-v2.md`.
Check 2 also accepts "no approved requirement" (maintainer approved
2026-11-28, after the Sol rescore showed "the existing plan's retry task
has no approved requirement" failing it; Sonnet verdicts unchanged).
