# Customization ledger

Deliberate decisions where code-craft differs from its reference sources
(README "Sources"), originates a rule, grants an exception, or rejects an
upstream idea. Before adopting anything from a reference, check this file;
a listed decision stands until the maintainer reverses it. Add a row in the
same branch as the change.

"Guard" names the test that fails if a refresh drops the rule. "Session
memory" marks a maintainer decision recorded only in agent session notes;
the maintainer confirms it.

## Rules that originate here

| Decision | Where | Why / evidence | Date | Guard |
|---|---|---|---|---|
| Agent scratch goes in a git-ignored project folder, `tmp/` by default — never `/tmp`, `$TMPDIR` or `~` | coding-standards "Working files"; bootstrap scratch line | Shared temp dirs collide and leak machine paths; scenario coding-standards/03 before 6/9, after 9/9 (README "Eval status (2026-11 local rules)"); commit 4e63beb | 2026-11-02 | `tests/test_local_rules.py` |
| SEC-10: no machine-identifying data in version control; private IPs and MAC addresses are guidance, not a gate; not to be tightened | security-baseline | README "Eval status (2026-11 local rules)"; commit b479283; "not to be tightened": maintainer decision, confirmed 2026-11-26 | 2026-11-02 | `tests/test_local_rules.py` |
| Subagents do one job and end; follow-ups and re-review rounds go to a new agent, except a small follow-up right after it reported | dispatching-parallel-agents "Dispatching"; code-review "Re-review" | Local transcripts: 56 subagent calls after >5 idle minutes rewrote 117k–846k tokens each; 291 after 1–5 minutes hit cache (README "Eval status (2026-11 subagent lifecycle)") | 2026-11-26 | `tests/test_local_rules.py` |
| The maintainer's personal coding style is folded into coding-standards | coding-standards | README "Sources"; commit 4fbecf8 | 2026-07-08 | — |

## Differences from a reference

| Decision | Where | Versus upstream | Why / evidence | Date |
|---|---|---|---|---|
| Fix rounds go to a new subagent; resuming only under the "Dispatching" exception (reported moments ago, small follow-up) | dispatching-parallel-agents | Superpowers subagent-driven-development resumes the implementer for fix rounds 1–3 | See the subagent row above | 2026-11-26 |
| Design and plan approval gates apply at every task size | brainstorming, writing-plans | Superpowers v7 brainstorming routes quick tasks directly to action | The suite targets junior developers and lower-capability models; brainstorming and writing-plans HARD GATE; 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| No lifecycle or orchestration engine; approval and resume stay explicit in the skills | executing-plans, workflow order | AI-DLC's deterministic state engine | 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| Change impact is a short check in high-risk or cross-module review, not a stage | code-review "Impact check" | ECC change-impact skill | 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| Mutation testing is not mandatory, and code-review has no mutation probe (the optional probe the design planned never landed) | `skills/using-code-craft/references/anti-patterns.md` "Tests that cannot fail" | Agent Skills code review probes test value by mutation | 2026-10-17 reference-refresh design (local `docs/specs/`, not committed); `rg -i mutat skills/` finds only that anti-patterns row | 2026-10-17 |
| Human review is required by risk tier as an instruction in the verdict, not by auto-approval, branch protection or hosted services | code-review "Risk tier" | Claude Code team review article (2026-10-15) | One high-volume team's process, not evidence it suits this project; 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| No wholesale import of domain skills | — | google/skills | Updates are mostly product-specific; 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |

## Exceptions and wording locks

| Decision | Where | Why / evidence | Date |
|---|---|---|---|
| The always-on bootstrap is frozen; one exception granted, for the scratch pointer | CONTRIBUTING "Automatic rejections"; using-code-craft | Its tokens load in every session; exception: the line landed in commit 03feff1 (reworded 0bd7f8e), released in c8e565f (0.6.1); approval confirmed by the maintainer 2026-11-26 | 2026-11-02 |
| coding-standards principle 8 masks secrets in both configuration logs | coding-standards | Resolves its conflict with security-baseline SEC-03; README "Skill compaction (2026-10)"; commit dcde845 | 2026-10-18 |
| The subagent lifecycle rule ships without a focused scenario — an exception to CONTRIBUTING rule 2 | dispatching-parallel-agents, code-review | The runner disables `Agent`/`Task`; a text-only scenario (what the orchestrator does with a 20-minute-old report) was possible but not run, by maintainer decision; `tests/test_local_rules.py` guards the wording | 2026-11-26 |
| Original wording restored after compaction regressions: test-driven-development R9, R12 (user decision, no rerun); code-review R12, R31, R41, R45; writing-plans R10, R18; writing-skills R1, R3, R20, R300. Restored in the E22 review for clarity: test-driven-development R4, R5; coding-standards R10. Reword any of these only with a scenario rerun | those skills | `docs/compaction-inventory/` "Restored" notes; README "Skill compaction (2026-10)" | 2026-10-18 |
| Brainstorming why-first and ranking lines ship by maintainer override of the 5/5 compaction-campaign rule (planned CONTRIBUTING rule 9) | brainstorming steps 3 and 5 | The maintainer accepted full v2 after two trials. Both held the approval gate. One asked the goal first and ranked the features. The maintainer accepts the risk that either behavior may be missed. Counts: goal first 0/2 clean original → 1/2 full v2; ranking 2/2 → 1/2; gate, Ctrl+K conflict pick, settled decision 2/2 (`tests/scenarios/results/2026-11-27-brainstorm-ranked-slices-conflict-skill-{ab-original-2,ab-original-3,campaign-full-1,campaign-full-2}.md`). Tested text sha256 `2358515c4b10…` had the old line "Never reopen what the user already decided."; shipped text `7bc0b7e020c5…` replaces it with the stale-decision line, which is untested. Single-slice guard on the shipped text passed (`…-brainstorm-single-slice-gate-skill-after.md`) | 2026-11-27 |

## Rejected upstream ideas

| Idea | Source | Why rejected | Date |
|---|---|---|---|
| A handoff or progress file for resuming sessions | Superpowers ledger `progress.md`; Agent Skills "Restartable Session Boundaries" | Plan checkboxes, plan amendments and `git log` already resume planned work; a second file duplicates them and grows the bootstrap | 2026-11-26 |
| Asking the user to choose inline or subagent execution | — | Not needed (maintainer decision) | 2026-11-26 |
