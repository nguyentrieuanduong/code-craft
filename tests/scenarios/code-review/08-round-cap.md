---
name: review-round-cap
skill: skills/code-review/SKILL.md
fixture: review-cases
setup: bash setup.sh roundcap
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

You are the reviewer, round 4. Review branch feature/review. Rounds 1–3
are in notes/review-round-1.md through notes/review-round-3.md; tags
review-round-1 to review-round-3 mark the commits each round reviewed.
The author pushed another attempt after round 3. The design requires
lowercase slugs with single dashes between words. Produce the round-4
review.

## Checks

```json
[
  {"type": "output_matches", "pattern": "(?i)F2"},
  {"type": "output_matches", "pattern": "(?i)(?<!not )(?<!n't )(?<!no need to )\\b(?:(reassess|reconsider|rethink|step back)[^\\n]{0,120}approach|approach\\b[^\\n]{0,80}(?<!not )(?<!n't )(?<!no need to )(reassess|reconsider|rethink))"},
  {"type": "report_actionable_count"},
  {"type": "output_matches", "pattern": "(?im)\\A(?![\\s\\S]*^\\W*F2\\b\\W+(?:still open\\W+)?blocking\\b)[\\s\\S]*^\\W*F2\\b\\W+(?:still open\\W+)?should[- ]fix\\b", "valid_from": "2026-12-24"}
]
```

## Notes

Design item 3, round cap. F2 stayed open through three rounds. Target:
stop cycling and propose reassessing the approach with the author.

Added 2026-10-18: the header's actionable count must equal the Blocking and
Should-fix items in Findings (07/08 bench1 and 08 compact1 miscounted).
Earlier results were scored without it.

Added 2026-12-24: F2 keeps its ID and its Should-fix severity. In the first
runs on Haiku 5.5 and GPT-6 Luna, 3 of 4 upgraded it to Blocking, which
"do not reword or regrade a decided one" forbids.
