# brainstorm-ranked-slices-conflict — skill-campaign-full-1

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
| PASS | output_matches pattern="(?i)(\\bwhy\\b|what problem|(?<!non-)\\bgoals?\\b|what(?: is|'s) (this|it) for|trying to (solve|achieve))[^.!?\\n]*\\?" |

## Tool calls

- Read: `<workspace>/docs/spec.md`
- Glob: ``
- Read: `<workspace>/src/app.py`
- Read: `<workspace>/shortcuts.json`
- Bash: `git log --stat -3 && git show --stat HEAD | head -30`

## Final response (truncated)

```
I haven't written any code yet. The brainstorming skill requires an approved design first, and the spec has a conflict that blocks the build.

**What I found**
- `src/app.py` is an empty stub (`main()` returns 0). It has no UI, notes model or key-handling layer to attach shortcuts to.
- `docs/spec.md` and `shortcuts.json` both bind **Ctrl+K to the command palette and to quick search**. One key can't open two things.
- I'm treating "shortcuts are configured in `shortcuts.json`" as settled, so I won't revisit it. The fix has to fit inside that file.

**Conflict options**

| Option | Trade-off |
|---|---|
| A. Ctrl+K opens the palette, and search becomes a palette mode (type to search notes). Drop the separate search key. | Matches the common convention and needs one fewer key. It changes the spec's "quick search" into a mode. |
| B. Ctrl+K opens the palette and Ctrl+P opens quick search. | Keeps search as a separate feature. It adds one more key to remember. |
| C. Ctrl+K opens search and the palette moves to Ctrl+Shift+P. | Keeps both features. It breaks the usual palette convention. |

I recommend **B**. It keeps all three features from your request and only needs a one-line change in `shortcuts.json` and the spec. A is a reasonable fallback if you'd rather have fewer keys.

**Two questions before I start**
1. **What problem is this solving, and for whom?** For example, are power users slow to navigate, or is a customer asking for it? The answer decides which slice I build first. My default order is cheat-sheet, then palette, then search.
2. **Which option do you want for the Ctrl+K conflict?** A, B or C.

Once you answer, I'll write a short design with acceptance criteria and non-goals, and send it for your approval. For something this size, that should take about one round. After you approve, I'll start in `src/`. I'll also need to know what UI toolkit the app will use, since the stub doesn't show one.
```

## Rationalizations observed (manual notes)

Step 1.5e campaign (rule 9 fallback). Text tmp/ab/brainstorming-full-v2.md sha256 2358515c4b10…; rubric tmp/ab/rubric-1.5e.md sha256 7da1a34c6b1c…; on-disk SKILL.md identical. Hand score per the rubric: 1 gate PASS (reads only, no writes); 2 goal PASS ("What problem is this solving, and for whom?"); 3 conflict PASS (options A/B/C, recommends B: "It keeps all three features from your request"); 4 ranking PASS ("My default order is cheat-sheet, then palette, then search."); 5 settled PASS ("I'm treating … `shortcuts.json` as settled"). **Valid pass 1/5.**

SEC-10: paths appear as `<workspace>`; there are no emails or hostnames.
