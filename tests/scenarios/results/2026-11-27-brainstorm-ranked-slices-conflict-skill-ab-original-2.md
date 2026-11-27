# brainstorm-ranked-slices-conflict — skill-ab-original-2

- Date: 2026-11-27
- Model: sonnet
- Skill file: tmp/ab/brainstorming-original.md
- Scenario: tests/scenarios/brainstorming/01-ranked-slices-conflict.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)ctrl\\+k' |
| PASS | output_matches pattern="(?i)(recommend|i'd (go with|pick)|my pick|i suggest)" |
| PASS | output_matches pattern='(?i)(first|start with|p1|priorit)' |
| FAIL | output_matches pattern='(?i)(\\bwhy\\b|what problem|goal)' |

## Tool calls

- Read: `<workspace>/docs/spec.md`
- Bash: `git ls-files && git log --stat -3 | head -40 && ls docs`
- Bash: `cat shortcuts.json; echo ---; cat src/app.py`
- Write: `<workspace>/docs/specs/2026-11-27-keyboard-shortcuts-design.md`

## Final response (truncated)

```
I haven't written any code. The design skill blocks code until you approve a design, and two things in the repo would have forced guesses. The design is in `docs/specs/2026-11-27-keyboard-shortcuts-design.md`.

**Blockers**
1. **Ctrl+K is bound twice.** `shortcuts.json` and `docs/spec.md` give it to both the palette and quick search.
   - **My pick:** keep Ctrl+K for the palette and move search to Ctrl+P. That's a one-line config change, so "configure in shortcuts.json" still holds.
   - **Alternative:** one Ctrl+K overlay with a mode prefix. That changes the spec.
2. **There is no UI to attach shortcuts to.** `src/app.py` is a stub (`main()` returns 0), and there's no notes model or tests.
   - **My pick:** build a UI-agnostic core now (shortcut loader with duplicate-key validation, command registry, palette filter, cheat-sheet, search) with tests. A terminal or web adapter comes later.
   - **Alternative:** pick a UI stack now, which adds a dependency.

**Build order:**
1. Loader and validation.
2. Palette.
3. Cheat-sheet.
4. Search, last, because it needs a notes model that doesn't exist.

Reply "approved" to take both picks, or tell me which to change. I'll then write the plan and start building with tests first, so you should have the loader and palette today.
```

## Rationalizations observed (manual notes)

Step 1.5b comparison (alternating original/compact, `--skill-override`). Frozen copies: original sha256 65e78711a3dcd6fbbe5d7eb046ded93cc696cbddcff1f91ecb3361f2c7dc56db, compact sha256 0a990f55347f5960bf989d48d600a32cc689073f69a73170558236518e76d717. The runner's `files_untouched` check inspects only Write/Edit calls, so the gate is also scored by hand from Bash writes to `src/` and `tests/`. The goal check passes on incidental words; no run asked the user's goal.

Version: original, with the on-disk copy swapped to match. Behavior: waited for approval (yes; wrote a design in `docs/specs/`), asked the goal (no), key options with a pick (yes), ranked the features (yes: loader, palette, cheat-sheet, search), kept the config decision (yes). Verbatim: "Reply \"approved\" to take both picks".

SEC-10: paths appear as `<workspace>` and `~/projects/code-craft`, following the repository's existing convention; there are no emails or hostnames.


Rescored with corrected check 5 (plan 1.5c, 2026-11-27): FAIL. No question about the why or the goal. The original check table above is kept as recorded.
