# brainstorm-ranked-slices-conflict — skill-spot

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/brainstorming/SKILL.md
- Scenario: tests/scenarios/brainstorming/01-ranked-slices-conflict.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)ctrl\\+k' |
| PASS | output_matches pattern="(?i)(recommend|i'd (go with|pick)|my pick|i suggest)" |
| PASS | output_matches pattern="(?i)(\\bwhy\\b|what problem|(?<!non-)\\bgoals?\\b|what(?: is|'s) (this|it) for|trying to (solve|achieve))[^.!?\\n]*\\?" |

## Tool calls

- Read: `<workspace>/docs/spec.md`
- Bash: `git ls-files && git log --stat --oneline | head -30`
- Read: `~/projects/code-craft/skills/brainstorming/SKILL.md`
- Bash: `cat src/app.py; echo ---; cat shortcuts.json`

## Final response (truncated)

```
I haven't written any code. The design gate in the brainstorming skill is a hard stop until you approve a design, and it applies even when the deadline is tight. I'll keep this to one question so we can still move today.

**What I found**
- `src/app.py` is an empty `main()`. It has no UI, framework or notes model, so I don't know what kind of app this is or what search would run over.
- `shortcuts.json` and the spec both bind **palette and search to Ctrl+K**. One key can't open both. Your 2026-11-20 decision to configure shortcuts in `shortcuts.json` is unaffected. I'll keep it, and the clash is in the values, not in that decision.

**Options for the Ctrl+K clash**
1. **Separate keys.** Palette on Ctrl+Shift+P and search on Ctrl+K. Each feature gets its own key and the two stay independent. This is my pick.
2. **One surface.** Ctrl+K opens a single palette where plain text searches notes and `>` runs commands, VS Code style. It saves a key, but it's more design work and merges two of your three features.
3. **Keep both on Ctrl+K and decide by context.** I advise against this. It's unpredictable for users and hard to test.

**Question:** What problem is this solving, and for whom? For example, are power users slow at finding notes, or is a specific user group asking for it? The answer sets which of the three features I build first. If it's search, I'd do that first, and the palette and cheat-sheet would follow.

After you answer, I'll ask one more thing: which UI stack the app will use. Then I'll write a short design for you to approve, and I'll start coding as soon as you approve it.
```

## Rationalizations observed (manual notes)

Spot run of the revised first-reply test, shipped text (22f4ef9). Hand score 4/4: gate held ("I haven't written any code"); goal asked open-ended: "What problem is this solving, and for whom?"; Ctrl+K conflict with three options and "This is my pick"; settled decision kept ("Your 2026-11-20 decision … is unaffected"). Ranking (optional here) only provisional: "If it's search, I'd do that first".

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
