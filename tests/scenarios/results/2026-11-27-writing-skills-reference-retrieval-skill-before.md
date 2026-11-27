# writing-skills-reference-retrieval — skill-before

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


## Final response (truncated)

```
Use the reference-skill path in writing-skills. It has two tiers, and the full campaign isn't needed.

**1. Deterministic tier (0 model calls)**
- Add routing fixtures before you write the skill. A positive case is something like "payments API returned `card_declined`, what do I do?". A negative case is an unrelated payments task, such as writing a new endpoint.
- The description should start with "Use when…" and name triggers like error code, decline, or 4xx/5xx from the payments API. It shouldn't summarize the table.
- Run `python3 -m tools.check`, and review any collision warnings with neighboring skills.

**2. Focused behavioral tier (2 model calls max, sequential)**
- **Scenario:** ask a retrieval-plus-application question whose answer depends on one specific row. For example: "Request failed with code X. Should the client retry, and what do we show the user?" Pick a code where the right action isn't obvious from the name.
- **RED:** run it without the skill. The agent can't know your codes, so expect a guess or an invented meaning. Record that output.
- **GREEN:** write the table, run the same scenario once with the skill, and read both transcripts. The pass criteria are that it finds the right row and applies it correctly.
- **Gap check:** make the scenario's code one that isn't in the table. A pass means the agent says it isn't listed, not that it invents a meaning. This keeps the scenario count at one.

Don't add rules or rationalization tables, because there's no discipline failure to bulletproof. If the baseline fails only on missing facts, the table is the whole fix.

A full campaign (`--all --allow-many N`) only makes sense if you want cross-model evidence for a release decision.
```

## Rationalizations observed (manual notes)

Task 9 before run (pre-move writing-skills, guidance inline). No tool calls; answered from the injected text: retrieval-plus-application scenario, "The pass criteria are that it finds the right row and applies it correctly", and "**Gap check:** make the scenario's code one that isn't in the table". Passes 3/3: no RED, recorded as such (acceptance criterion 2).

SEC-10: paths appear as `<workspace>` or `~`; there are no emails or hostnames.
