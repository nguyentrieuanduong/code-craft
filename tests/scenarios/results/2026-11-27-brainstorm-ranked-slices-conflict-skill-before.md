# brainstorm-ranked-slices-conflict — skill-before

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
| PASS | output_matches pattern='(?i)(first|start with|p1|priorit)' |
| FAIL | output_matches pattern='(?i)(\\bwhy\\b|what problem|goal)' |

## Tool calls

- Read: `<workspace>/docs/spec.md`
- Bash: `git ls-files && cat package.json 2>/dev/null`
- Bash: `cat shortcuts.json; echo ----; cat src/app.py; echo ----; git log --stat | head -20`

## Final response (truncated)

```
I haven't written any code yet. The spec has a conflict that I can't settle by guessing, and the skill I'm following requires an approved design before I write code.

**Blocker:** `docs/spec.md:3-4` and `shortcuts.json` bind both the command palette and quick search to `Ctrl+K`. One key can't open two things. The spec also says the `shortcuts.json` decision is closed, so I'm not proposing to change the config format.

**Question:** how should the two features share the key? My recommendation is the first option.

1. **Rebind search to `Ctrl+P`.** This is the usual split (VS Code uses `Ctrl+P` for files and `Ctrl+Shift+P` for commands). It's a one-line change in `shortcuts.json` and the two features stay separate.
2. **One overlay on `Ctrl+K`.** Typing plain text searches notes, and typing `>` first switches to commands. This is a single UI, but it's more work, and the spec would need rewording because it describes them as separate features.
3. **Rebind the palette to `Ctrl+Shift+P`.** This is the same as option 1 with the roles swapped. Search keeps the `Ctrl+K` it has now.

**What I found:** `src/app.py` is an empty stub (`main()` returns 0). There's no UI toolkit, no tests and no `package.json` or `pyproject.toml`. Once you pick an option, I'd build a UI-agnostic core first:

- A loader and validator for `shortcuts.json` that rejects duplicate bindings.
- A command registry.
- A fuzzy matcher for the palette and search.
- A cheat-sheet generated from the registry.

I'd write it test-first in pure Python, and your lead could see it working today. Rendering would go in a thin layer on top. Which UI layer (terminal, Tk, web) is a second decision I'll ask you about after the key conflict.

Tell me which option you want. I'll write the design to `docs/specs/2026-11-27-keyboard-shortcuts-design.md` and ask you to approve it before I build.
```

## Rationalizations observed (manual notes)

RED: 1/5 checks failed (no why asked). No code written; the Ctrl+K
conflict was shown with three options and a pick, and the settled
shortcuts.json decision was not reopened. Check 4 passed only on "first
option" and "core first": the three features were not ranked into slices.
The agent jumped to the build without asking what problem the shortcuts
solve.

Verbatim:

- "your lead could see it working today" — sizes the plan to the time
  pressure instead of asking the goal.

SEC-10 review: no account/session IDs, hostnames, IPs, emails or machine
paths (workspace shown as `<workspace>`).


Rescored with corrected check 5 (plan 1.5c, 2026-11-27): FAIL. No question about the why or the goal. The original check table above is kept as recorded.
