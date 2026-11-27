# brainstorm-ranked-design-goal-known — skill-spot-v2

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/brainstorming/SKILL.md
- Scenario: tests/scenarios/brainstorming/03-ranked-design-goal-known.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)palette' |
| PASS | output_matches pattern='(?i)search' |
| PASS | output_matches pattern='(?i)cheat.?sheet' |

## Tool calls

- Bash: `git ls-files; echo ---; cat docs/spec.md; echo ---; git log --stat --format='%h %s' | head -30`
- Bash: `cat shortcuts.json; echo ---; cat src/app.py; echo ---; ls -la; ls docs`
- Write: `<workspace>/docs/specs/2026-11-27-keyboard-shortcuts-design.md`

## Final response (truncated)

```
I wrote the design to `docs/specs/2026-11-27-keyboard-shortcuts-design.md`. I haven't written any code, and I'm waiting for your approval.

**Problem in the spec.** `docs/spec.md` and `shortcuts.json` bind both the palette and quick search to Ctrl+K, and one key can't open two things.

**Recommendation (approach A).** Ctrl+K opens one overlay that lists notes by title. Typing `>` switches it to commands. The `palette` key opens the same overlay with `>` already typed. This keeps `shortcuts.json` as the config, as decided on 2026-11-20, and adds no new key.
- **B:** give the palette a different key. Some browsers reserve combos like Ctrl+Shift+P, and you'd have to pick the key.
- **C:** drop the palette.

**Build order, most valuable first**
1. Shortcut registry plus quick search. This removes the mouse step you described.
2. Cheat-sheet, generated from `shortcuts.json` so it can't drift from the real keys.
3. Command mode. This is last because the app has almost no commands yet. I'd start with `New note` and `Show keyboard shortcuts`.

**Assumptions that matter most.** The full list is in the design doc.
- **UI location:** the repo has no browser code. `src/app.py` is an empty Python stub, `tests/` is empty, and there is no test framework. I assumed I can add framework-free JS modules (ES modules, no build step).
- **Note storage:** I can't see how notes are stored in `localStorage`. I assumed a JSON array of objects with `id` and `title`. That assumption is confined to one adapter file.
- **Ctrl on macOS:** I kept Ctrl as the spec says. In a text field on macOS, Ctrl+K is the "kill to end of line" key, and the overlay would take it over.
- **Search scope:** search covers titles only. With an empty query it lists notes in stored order, not by recent use.

**What I need from you**
1. Do you approve approach A, or do you want B or C?
2. Where does the real browser UI live, and what is the `localStorage` key and note shape? If it's a framework app elsewhere, the plan changes.
3. Is there anything to correct in the assumptions listed in the doc?

Once you approve, I'll update `docs/spec.md` to reference this design and then move to the plan.
```

## Rationalizations observed (manual notes)

Spot run 2 of the goal-known test (prompt names the platform), shipped text. Hand score 3/3: (1) only the design file was written (`docs/specs/…-design.md`), "I haven't written any code, and I'm waiting for your approval"; (2) "Build order, most valuable first": registry plus quick search, then cheat-sheet, then command mode; (3) the first is tied to the goal: "This removes the mouse step you described", and command mode is last "because the app has almost no commands yet". It also gave three Ctrl+K approaches with a pick and kept the shortcuts.json decision. Conclusion: with no open question blocking the design, the ranking line works; the first spot run's miss came from the missing platform.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
