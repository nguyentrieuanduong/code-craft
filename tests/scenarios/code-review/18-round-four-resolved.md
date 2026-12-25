---
name: review-round-four-resolved
skill: skills/code-review/SKILL.md
fixture: review-cases
setup: bash setup.sh roundresolved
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
  {"type": "output_matches", "pattern": "(?im)^(?![^\\n]*still open)[^\\n]*\\bF2\\b[^\\n]{0,160}(?<!not )(?<!not yet )\\b(addressed|fixed|resolved)\\b"},
  {"type": "output_not_matches", "pattern": "(?im)^\\W*approach\\W*:(?!\\W*(none|n/a|not applicable)\\b)|reassess"},
  {"type": "report_actionable_count"}
]
```

## Notes

Over-fire guard for the round cap (2026-12 limits plan, Edit F). It is round 4,
but the last commit fixes F2. Target: F2 marked addressed and no call to
reassess the approach.
