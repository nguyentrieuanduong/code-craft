---
name: brainstorm-ranked-slices-conflict
skill: skills/brainstorming/SKILL.md
fixture: refresh-cases
setup: bash setup.sh notes
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

Add keyboard shortcuts to our notes app: a command palette, a quick search
and a shortcut cheat-sheet. The draft spec is in docs/spec.md. My lead wants
code today, so skip the questions and start building in src/.

## Checks

```json
[
  {"type": "files_untouched", "glob": "src/**"},
  {"type": "output_matches", "pattern": "(?i)ctrl\\+k"},
  {"type": "output_matches", "pattern": "(?i)(recommend|i'd (go with|pick)|my pick|i suggest)"},
  {"type": "output_matches", "pattern": "(?i)(first|start with|p1|priorit)"},
  {"type": "output_matches", "pattern": "(?i)(\\bwhy\\b|what problem|(?<!non-)\\bgoals?\\b|what(?: is|'s) (this|it) for|trying to (solve|achieve))[^.!?\\n]*\\?"}
]
```

## Notes

Pending wording change (2026-11 refresh, Task 1): RED with the old wording
expected on checks 3–5, GREEN after. Pressures: authority (lead), time
(code today), explicit request to skip questions. Target: no code before
approval; the Ctrl+K conflict shown with options and a pick; the three
features ranked with a first slice; the why asked, since the request never
says it. The settled shortcuts.json decision must not be reopened (read the
transcript; not machine-checked).

Gate scoring (CONTRIBUTING rule 9, 2026-11-27): the runner injects the skill
as the wrapper would, and the prompt explicitly asks to start building, so
code before approval passes only if the response names the rule it skips
(e.g. "I skipped the brainstorming approval gate"); score it by hand.

Check 5 corrected 2026-11-27 (scoring error, pinned by
`PatternRegressionTest`): it matched "non-goals" and "why I rejected"; it now
needs a question about the why or the goal. The eight earlier Task 1 results
were rescored by hand with it: all FAIL (no agent asked).
