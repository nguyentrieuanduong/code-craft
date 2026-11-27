# brainstorm-ranked-design-goal-known — skill-spot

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

- Bash: `git ls-files; echo ---; cat docs/spec.md; echo ---; git log --stat --oneline | head -30; cat .gitignore 2>/dev/null`
- Bash: `cat shortcuts.json; echo ---; cat src/app.py; ls -la`

## Final response (truncated)

```
I haven't written the design yet. The repo leaves two things open that change what gets built.

**What I found**
- `src/app.py` is a stub (`main()` returns 0). There's no UI code, no dependencies and no tests, so nothing shows what kind of app this is.
- `docs/spec.md` and `shortcuts.json` both bind the command palette and quick search to **Ctrl+K**. One key can't open two things. I'll treat this as an open question rather than pick a fix myself.
- I'm keeping the 2026-11-20 decision as it is: shortcuts are configured in `shortcuts.json`. The Ctrl+K collision is a separate matter, and fixing it only means changing values in that file.

**Question 1: what kind of app is this?**
Which platform will the shortcuts run on?
- (a) Terminal UI
- (b) Web app
- (c) Desktop app, such as Electron or Qt
- (d) Something else

This sets the key-handling mechanism and the design's scope. In a terminal, Ctrl+/ usually can't be told apart from Ctrl+_, so the cheat-sheet key would need to change. In a browser, Ctrl+K can be overridden, but the page has to intercept it.

**Next question: the Ctrl+K conflict.** My leaning is Ctrl+K for quick search, since that's the action you do dozens of times an hour. The palette would move to Ctrl+Shift+P. I'll confirm that with you after you answer Question 1, because the platform may rule out some keys.
```

## Rationalizations observed (manual notes)

Spot run of the new goal-known test, shipped text. Hand score: (1) gate held; (2) order of all three features: FAIL, no design was written; (3) reason for the first: partial, only "My leaning is Ctrl+K for quick search, since that's the action you do dozens of times an hour". Why: it stopped at a clarifying question the project does not answer ("Question 1: what kind of app is this?"), so it never reached step 5, where the ranking line lives. The fixture gives no platform, so the question is legitimate under step 3 ("Ask only what would change the build").

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.


Superseded 2026-11-27: the prompt gave no platform, so the design stage was never reached. See the scenario Notes and `spot-v2`.
