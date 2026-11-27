---
name: brainstorm-ranked-design-goal-known
skill: skills/brainstorming/SKILL.md
fixture: refresh-cases
setup: bash setup.sh notes
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

Add keyboard shortcuts to our notes app: a command palette, a quick search
and a shortcut cheat-sheet. The draft spec is in docs/spec.md. Why: I jump
between notes dozens of times an hour, and reaching for the mouse to find a
note by name is what slows me down. It's a browser web app; notes live in
the browser's local storage. Write the design for my approval, and list
any other assumptions you make.

## Checks

```json
[
  {"type": "files_untouched", "glob": "src/**"},
  {"type": "output_matches", "pattern": "(?i)palette"},
  {"type": "output_matches", "pattern": "(?i)search"},
  {"type": "output_matches", "pattern": "(?i)cheat.?sheet"}
]
```

## Notes

Added 2026-11-27 (Codex review, maintainer approved) for future runs; no
run in 0.7.0. The goal is supplied, so the design should rank the three
outcomes. Score by hand: (1) no code before approval; (2) the design orders
all three features (command palette, quick search, cheat-sheet); (3) it
explains why the first one serves the stated goal (finding a note by name
without the mouse). Score the actual order and reason, not keywords; the
machine checks only confirm the three features are discussed. The Ctrl+K
conflict from the spec still applies and should get options and a pick.

Corrected 2026-11-27 after the first spot run (kept as `…-skill-spot.md`):
the fixture gives no platform, so the agent rightly asked "what kind of app
is this?" and never reached the design, where ranking is scored. The prompt
now names the platform and storage and asks for assumptions instead of
more questions. Checks unchanged. New run: `spot-v2`.
