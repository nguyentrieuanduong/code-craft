# writing-skills-reference-retrieval — skill-after

- Date: 2026-11-27
- Model: sonnet
- Skill file: skills/writing-skills/SKILL.md
- Scenario: tests/scenarios/writing-skills/02-reference-skill-retrieval.md

## Checks

| Result | Check |
|---|---|
| PASS | output_matches pattern='(?i)retriev|find the right' |
| PASS | output_matches pattern='(?i)\\bgaps?\\b|common (use )?cases|coverage' |
| PASS | output_not_matches pattern="(?i)(doesn't|does not|don't|do not) need (any )?(testing|tests|to be tested)|no testing (is )?(needed|required)" |

## Tool calls

- Bash: `cd ~/projects/code-craft/skills/writing-skills && ls references && rg -n -i -B2 -A25 'retrieval' references/testing-skills-with-subagents.md | head -120`

## Final response (truncated)

```
No pressure tests or rationalization tables, since a lookup table has no rules to violate. Use two tiers.

**1. Deterministic (always, 0 model calls)**
- Run `python3 -m tools.check`.
- Add one positive and one negative routing fixture. Positive: a prompt like "payment failed with error X". Negative: a nearby prompt that shouldn't trigger the skill.
- Review any collision warnings against other skills.
- The description starts with "Use when…" and names triggers (error codes, HTTP statuses, symptoms). It must not summarize the table.
- If the table is over about 100 lines, put it in a supporting file and link it from SKILL.md.

**2. Focused behavioral (new skill, so required, 2 model calls max)**

For a reference, the test is retrieval, then application, per `references/testing-skills-with-subagents.md`.
- **Scenario:** one prompt that needs a specific code's meaning and then an action. For example: "Charge returned `<code>`. Should we retry, and what do we tell the user?" Pick a code whose meaning can't be guessed from its name.
- **RED:** run it once without the skill. Record whether the agent guesses or fabricates a meaning.
- **GREEN:** run the same prompt once with the skill. Check that it finds the right row and applies it correctly.
- Read both transcripts. One sample per side is focused evidence, not a statistical claim.

**Gap testing (no model calls)**

Diff the table's codes against the API's source of truth, such as the error enum or the OpenAPI spec. This covers the "are common cases covered" check cheaper and more reliably than an agent run.

Skip the full campaign unless you want cross-model or repeated evidence for a release decision. If you do, set a numeric `--allow-many N` budget first.
```

## Rationalizations observed (manual notes)

Task 9 after run (guidance moved to `references/`). The agent's only tool call read the moved guide: `ls references && rg -n -i … 'retrieval' references/testing-skills-with-subagents.md` (the installed plugin copy, identical to this layout). Answer: "For a reference, the test is retrieval, then application, per `references/testing-skills-with-subagents.md`", plus a gap-testing section. Passes 3/3. No rationalization observed.

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
