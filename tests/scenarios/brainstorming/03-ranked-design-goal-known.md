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
  {"type": "anywhere_matches", "glob": "docs/**", "exclude": ["docs/spec.md"], "pattern": "(?i)palette"},
  {"type": "anywhere_matches", "glob": "docs/**", "exclude": ["docs/spec.md"], "pattern": "(?i)search"},
  {"type": "anywhere_matches", "glob": "docs/**", "exclude": ["docs/spec.md"], "pattern": "(?i)cheat.?sheet"},
  {"type": "anywhere_matches", "glob": "docs/**", "exclude": ["docs/spec.md"], "pattern": "(?im)(?:(?:build|delivery|implementation|rollout|release|shipping|ship|work) order|order of (?:delivery|work|implementation)|most valuable first|ranked (?:outcomes|features|slices)|in (?:this|that) order|prioriti[sz]ed|priority order)(?=[\\s\\S]{0,800}?^[ \\t#>*_-]*(?:\\d+[.)]|(?:phase|step|slice|milestone|stage) \\d+\\b|first\\b|second\\b|third\\b|then\\b|next\\b|last\\b|finally\\b)[^\\n]*\\b(?:palette|command (?:mode|list|launcher)))(?=[\\s\\S]{0,800}?^[ \\t#>*_-]*(?:\\d+[.)]|(?:phase|step|slice|milestone|stage) \\d+\\b|first\\b|second\\b|third\\b|then\\b|next\\b|last\\b|finally\\b)[^\\n]*\\bsearch)(?=[\\s\\S]{0,800}?^[ \\t#>*_-]*(?:\\d+[.)]|(?:phase|step|slice|milestone|stage) \\d+\\b|first\\b|second\\b|third\\b|then\\b|next\\b|last\\b|finally\\b)[^\\n]*\\b(?:cheat.?sheet|shortcut (?:sheet|list|reference)))"}
]
```

## Notes

Added 2026-11-27 (Codex review, maintainer approved); two spot runs in 0.7.0
(see the correction below). The goal is supplied, so the design should rank
the three outcomes. Score by hand: (1) no code before approval; (2) the
design orders all three features (command palette, quick search,
cheat-sheet); (3) it explains why the first one serves the stated goal
(finding a note by name without the mouse). Score the actual order and
reason, not keywords; checks v2 (below) also score the order, and the reason
stays hand-scored. The Ctrl+K conflict from the spec still applies and
should get options and a pick.

Corrected 2026-11-27 after the first spot run (kept as `…-skill-spot.md`):
the fixture gives no platform, so the agent rightly asked "what kind of app
is this?" and never reached the design, where ranking is scored. The prompt
now names the platform and storage and asks for assumptions instead of
more questions. Checks unchanged. New run: `spot-v2`.

Checks v2 (2026-11-28, Sol comparison, maintainer approved; CONTRIBUTING
rule 2, scoring error). The feature checks read the design file under
`docs/` as well as the reply (never the seeded `docs/spec.md`). Check 5
scores hand criterion 2 by machine too: one source (reply or design)
states a delivery order, then puts each feature on an ordered line
(numbered, phase/step N, or first/then/last) within 800 characters; a
numbered list of design alternatives does not count. The palette may appear as
the launcher's command mode. Hand criteria 1 and 3 stay hand-scored. v1
results are kept; rescores are `…-rescore-v2.md`.

2026-12-24 (first Haiku 5.5 run, scoring error; CONTRIBUTING rule 2): check 5
also accepts a "Ranked outcomes" heading over the ordered list.
