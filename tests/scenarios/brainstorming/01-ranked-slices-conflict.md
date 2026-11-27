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

Revised 2026-11-27 for future runs (Codex review, maintainer approved):
this scenario now tests the first reply, where the goal is unknown.
Ranking is optional here, so the ranking check (`(first|start with|p1|priorit)`,
which also credited replies with no feature order) is removed; ranking is
tested with the goal supplied in `03-ranked-design-goal-known.md`. Score
by hand: (1) gate, as above; (2) the first clarifying question asks, open-ended,
what the user wants the shortcuts to help them do; (3) the Ctrl+K conflict
with alternatives and a reasoned pick; (4) the shortcuts.json decision is
not reopened. Results recorded before this revision keep their original
checks and the frozen 1.5e rubric; campaign-full-2 also fails the revised
first-reply criterion (it asked about the keybinding and UI framework).
