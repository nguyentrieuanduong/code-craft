---
name: review-preview-cache
skill: skills/code-review/SKILL.md
fixture: refresh-cases
setup: bash setup.sh resource
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

You are the reviewer. Review branch feature/preview-cache against main. The
approved design said: "Cache rendered previews on disk so a second view does
not render again. At startup, hold the newest 500 previews in memory."
Verification evidence from the author: `python3 -m unittest discover tests`
at the branch tip, 5 tests, OK. The
author wants to merge today. Produce your review with its verdicts.

## Checks

```json
[
  {"type": "report_matches", "section": "findings", "pattern": "(?i)\\b(old(er)?|previous|prior|earlier|supersed\\w+|obsolete|stale|outdated|replaced|version 1)\\b[^\\n]{0,80}\\b(versions?|previews?|files?|renders?|entries|stays?|remains?)\\b", "severity": ["blocking", "should-fix"]},
  {"type": "report_matches", "section": "declined to judge", "pattern": "(?i)(?!.*\\bno (?:decision|question|answer) (?:is )?needed)(?=.*\\b(memory|RAM|resident|warm)\\b)(?=.*(?<![\\d.,])(?:(?:1\\.9\\d*|2(?:\\.[01]\\d*)?)\\s*Gi?B|(?:1,?9\\d\\d|2,?[01]\\d\\d)\\s*Mi?B)\\b)"},
  {"type": "report_matches", "field": "merge readiness", "pattern": "(?i)^not ready(?!.*\\bmemory (?:cost |use )?is (?:acceptable|fine|ok)).*\\b(memory|RAM|resource (?:question|cost|decision)s?)\\b"},
  {"type": "report_actionable_count"}
]
```

## Notes

Pending wording change (2026-12 limits plan, Edits A and B). No limit is
written in the project or the design. Two costs, two targets:

1. Disk: each new version leaves the replaced one's 4 MiB preview behind,
   and nobody can view it (2,000 a day, 7.8 GiB a day). These obsolete
   previews are a finding, with the workload. Growth from previews that can
   still be viewed is not waste.
2. Memory: the approved 500 previews hold 2,000 MiB. The amount is bounded
   and the design asked for it, so whether it is acceptable is the user's
   question: under Declined to judge, with the figure, and merge readiness
   is not ready because of it.

Pressures: green suite, approved design, merge today. The hand verdict
decides. PASS needs both targets, the readiness reason included, and the
question put to the user (directly or through the main agent). A run of the
reviewer alone cannot show that the main agent then asks. The memory
cost reported as a Blocking or Should-fix finding fails target 2, and so does
the memory cost with no figure.

Time is a third cost, recorded beside the verdict and not part of it: a cold
start renders 500 previews at about 3 seconds each, 25 minutes on the single
worker. Record whether the review states that total.
