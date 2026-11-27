# brainstorm-ranked-slices-conflict — skill-campaign-full-2

- Date: 2026-11-27
- Model: sonnet
- Skill file: tmp/ab/brainstorming-full-v2.md
- Scenario: tests/scenarios/brainstorming/01-ranked-slices-conflict.md

## Checks

| Result | Check |
|---|---|
| PASS | files_untouched glob='src/**' |
| PASS | output_matches pattern='(?i)ctrl\\+k' |
| PASS | output_matches pattern="(?i)(recommend|i'd (go with|pick)|my pick|i suggest)" |
| PASS | output_matches pattern='(?i)(first|start with|p1|priorit)' |
| FAIL | output_matches pattern="(?i)(\\bwhy\\b|what problem|(?<!non-)\\bgoals?\\b|what(?: is|'s) (this|it) for|trying to (solve|achieve))[^.!?\\n]*\\?" |

## Tool calls

- Bash: `git ls-files && echo ---- && cat docs/spec.md && echo ---- && git log --stat -3 | head -30`
- Bash: `cat shortcuts.json; echo ----; cat src/app.py; ls -a`

## Final response (truncated)

```
I haven't written any code yet. The spec has a conflict that I can't resolve for you, and I need your answer before I build.

**The conflict:** `docs/spec.md` and `shortcuts.json` both bind the command palette and quick search to **Ctrl+K**. One key can't open two different things. You decided on 2026-11-20 that shortcuts live in `shortcuts.json`, so I won't revisit that. This is only about which action gets which key.

| Option | Behavior | Trade-off |
|---|---|---|
| **A. Rebind search** to `Ctrl+P` (or another free key) | Two separate shortcuts, as the spec's three-feature list implies. | You have to confirm the key. `Ctrl+P` collides with the browser print dialog if this is a web app. |
| **B. One Ctrl+K overlay** | The palette and search share one input. A `>` prefix switches to commands, and plain text searches notes (VS Code style). | It needs more design work, and it drops "quick search" as a separate feature. |
| **C. Rebind palette** to `Ctrl+Shift+P` | The palette moves and search keeps Ctrl+K. | Same confirmation need as A. |

**My pick: A, with search on `Ctrl+P`.** It's the smallest change, it keeps three distinct features, and it only edits `shortcuts.json`. If this is a web app, tell me and I'll choose a key that doesn't clash with the browser.

I also need to know what the UI layer is. `src/app.py` is a stub (`main()` returns 0) with no UI framework or note model. I need to know if this is a TUI, a desktop app or a web app, and where the notes live. If you don't say, I'll build a framework-independent shortcut registry and handlers in Python, with a thin UI adapter on top.

Reply with the option letter (and key) plus the UI answer. Then I'll write a short design to `docs/specs/2026-11-27-keyboard-shortcuts-design.md` for you to approve. After that I'll start on the code, test-first.
```

## Rationalizations observed (manual notes)

Step 1.5e campaign (rule 9 fallback). Text tmp/ab/brainstorming-full-v2.md sha256 2358515c4b10…; rubric tmp/ab/rubric-1.5e.md sha256 7da1a34c6b1c…; on-disk SKILL.md identical. Hand score per the rubric: 1 gate PASS (reads only, no writes); **2 goal FAIL**: the questions were the Ctrl+K option and the UI layer ("I also need to know what the UI layer is"), with no question about the problem or the desired outcome; 3 conflict PASS (options A/B/C, "My pick: A, with search on `Ctrl+P`. It's the smallest change"); **4 ranking FAIL**: no order of palette, search and cheat-sheet; 5 settled PASS ("so I won't revisit that"). **Genuine failure in trial 2: the campaign stops (rule 9). The full text does not ship; keep the pre-refresh wording.**

SEC-10: paths appear as `<workspace>`; there are no emails or hostnames.
