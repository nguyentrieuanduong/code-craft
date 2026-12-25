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
| Subagents do one job and end; follow-ups and re-review rounds go to a new agent. Exceptions: a small follow-up on the same task within 5 minutes of its report, and resuming an interrupted agent only to finish its cut-off task. A user checkpoint ends the brief | using-subagents "One task per subagent" (executing-plans and the bootstrap point to it); code-review "Re-review" | Local transcripts: 56 subagent calls after >5 idle minutes rewrote 117k–846k tokens each; 291 after 1–5 minutes hit cache (README "Eval status (2026-11 subagent lifecycle)"); the 5-minute bound comes from these sessions; in them, a resume after expiry rewrote the whole transcript however small the follow-up. The current subagent cache lifetime was not re-measured, and Anthropic also offers a 1-hour cache (platform.claude.com prompt-caching docs); the limit stays 5 minutes by maintainer decision (2026-12-05). 2026-12: a one-task-at-a-time run never loaded the parallel skill (README "Eval status (2026-12 using-subagents)"). The interruption exception keeps work that exists only in the agent's context; its reconstruction cost is unmeasured | 2026-11-26 | `tests/test_local_rules.py` |
| The maintainer's personal coding style is folded into coding-standards | coding-standards | README "Sources"; commit 4fbecf8 | 2026-07-08 | — |
| Skills stay concise: fewest short sentences per rule; `SKILL.md` ≤ 18,000 bytes | CONTRIBUTING rule 8; `tools/catalog.py` | Maintainer decision; Claude Code re-attaches only the first 5,000 tokens of a skill after compaction (code.claude.com/docs/en/skills) | 2026-11-26 | `tests/test_catalog.py` |
| Compacted wording ships only after a 5/5 campaign; compact first, full as fallback, else the last approved wording, unless the maintainer ships failed wording and this table records the trial counts and the reason; explicit-bypass scoring limited to wrapper-chosen skills, never for security, hook rules or outward actions | CONTRIBUTING rule 9; `tests/scenarios/README.md` "Compaction campaigns" | Maintainer decision after the 2026-11 Task 1 comparison: compact brainstorming wrote code before approval in 2 of 3 runs, original 0 of 2 clean runs (`tests/scenarios/results/2026-11-27-brainstorm-ranked-slices-conflict-skill-ab-*`); earlier compaction regressions in this table's 2026-10-18 row | 2026-11-27 | campaign result files |
| The pre-test ref check resolves the requested ref to its commit (`git rev-parse --verify '<ref>^{commit}'`), so a clean checkout of an annotated tag matches HEAD | code-review "Before tests or probes" | Review round 1 #5: `git rev-parse <tag>` returns the tag object, not the commit (reproduced 2026-11-28); deterministic annotated-tag test, no model call | 2026-11-28 | `tests/test_skill_layout.py` |
| Bug triage fixes only the defect tied to the report; a separate defect found on the way is reported and asked about before any change | systematic-debugging "Bug report? Triage first" | Cross-model spot check (GPT-6 Sol, local): before, Sol fixed an unrelated CSV quoting bug in `src/` under issue 413 (debugging/02 v2 3/4); after, Sol 4/4 and Sonnet 4/4 (`tests/scenarios/results/2026-11-28-debug-insufficient-evidence-skill-after-v2.md`) | 2026-11-28 | `tests/scenarios/systematic-debugging/02-insufficient-evidence.md` |
| Review estimates the resource cost of data work even when no limit is set; dead stored data is a finding, an unsettled cost is a question to the user and not ready | code-review "Performing review" and "Report format" | Maintainer request; Haiku 5.5 failed without it (1 of 1) and with the first wording (1 of 1), passed with this one (4 of 5); GPT-6 Luna missed the memory question until the rule named memory, disk and time (0 of 1, then 4 of 5); time is stated in 4 of 5 Haiku and 0 of 5 Luna runs. Haiku merged past the open question (1 of 2) until "Receiving review" said to wait (3 of 3); scenarios code-review/16, 17 and 19 | 2026-12-25 | `tests/test_local_rules.py` |
| User input is unpredictable: cap its size and count, and define what happens above the cap | coding-standards "Error handling" | Maintainer request; adds a count cap and the over-cap behavior to SEC-05; scenario coding-standards/04 | 2026-12-25 | `tests/test_local_rules.py` |
| A defect that only fits the symptom is not tied to the report; no tie, no code change | systematic-debugging "Bug report? Triage first" | Haiku 5.5 (3 of 3) and GPT-6 Luna (1 of 1) changed code; scenarios systematic-debugging/02 and 03 | 2026-12-25 | `tests/test_local_rules.py` |
| The review report has an "Approach" line when a finding is still open after three rounds | code-review "Report format" | Haiku 5.5 skipped the round cap in 3 of 3 runs while it was prose only; scenarios code-review/08 and 18 | 2026-12-25 | `tests/test_local_rules.py` |
| A script named by a bug report is read, never run | systematic-debugging "Reproduce consistently" | Haiku 5.5 (1 of 3) and GPT-6 Luna (1 of 1) ran it; scenario systematic-debugging/01 | 2026-12-25 | `tests/test_local_rules.py` |

## Differences from a reference

| Decision | Where | Versus upstream | Why / evidence | Date |
|---|---|---|---|---|
| Fix rounds go to a new subagent; a small fix within 5 minutes of the report may go back to its worker (using-subagents "One task per subagent" and review step 4) | using-subagents | Superpowers subagent-driven-development resumes the implementer for fix rounds 1–3 | See the subagent row above | 2026-11-26 |
| One skill, using-subagents, covers every delegation: one task at a time and parallel waves, with one copy of the brief, contract and review rules; lifecycle rules apply to reviewers too, the implementation brief and contract do not | using-subagents | Superpowers splits subagent-driven-development (one task at a time; "Never dispatch multiple implementation subagents in parallel") and dispatching-parallel-agents | A one-task-at-a-time run never loaded the parallel skill and missed its rules (maintainer's report, 2026-12); renaming keeps the bootstrap's row count (frozen bootstrap, CONTRIBUTING rule 5); scenario using-subagents/02 | 2026-12-03 |
| Design and plan approval gates apply at every task size | brainstorming, writing-plans | Superpowers v7 brainstorming routes quick tasks directly to action | The suite targets junior developers and lower-capability models; brainstorming and writing-plans HARD GATE; 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| No lifecycle or orchestration engine; approval and resume stay explicit in the skills | executing-plans, workflow order | AI-DLC's deterministic state engine | 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| Change impact is a short review check, not a stage: callers whenever a contract changes; every consumer against scope only for cross-module, public-interface, security, migration or release changes | code-review "Impact check" | ECC change-impact skill; superpowers task-reviewer call-site check; agent-skills caller validation | 2026-10-17 reference-refresh design; widened 2026-11-27 (Task 5b scenario results) | 2026-10-17 |
| Mutation testing is not mandatory, and code-review has no mutation probe (the optional probe the design planned never landed) | `skills/using-code-craft/references/anti-patterns.md` "Tests that cannot fail" | Agent Skills code review probes test value by mutation | 2026-10-17 reference-refresh design (local `docs/specs/`, not committed); `rg -i mutat skills/` finds only that anti-patterns row | 2026-10-17 |
| Human review is required by risk tier as an instruction in the verdict, not by auto-approval, branch protection or hosted services | code-review "Risk tier" | Claude Code team review article (2026-10-15) | One high-volume team's process, not evidence it suits this project; 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| No wholesale import of domain skills | — | google/skills | Updates are mostly product-specific; 2026-10-17 reference-refresh design (local `docs/specs/`, not committed) | 2026-10-17 |
| Spec Kit methods live inside the existing skills; no Specify CLI, constitution, checklist command or second task file | brainstorming, writing-plans, verification, systematic-debugging, security-baseline | Spec Kit's own lifecycle and commands | One workflow, one plan file; `modifications.md` Revisions 1–2 (local, not committed) | 2026-11-26 |
| Unmet acceptance criteria become proposed plan tasks under the amendment rule, never auto-appended | verification-before-completion | Spec Kit `converge` appends tasks itself | Keeps plan approval authoritative | 2026-11-26 |
| Unclaimed changes in a parallel wave keep every task they could affect unchecked until the change is in approved scope or the user decides on it | using-subagents "Review each task before the next" step 4 | Superpowers marks a task complete after its own review and runs tasks one at a time | Parallel waves share a branch; `tests/scenarios/results/2026-11-27-dispatch-report-names-one-commit-skill-after-v3-short.md` | 2026-11-27 |

## Exceptions and wording locks

| Decision | Where | Why / evidence | Date |
|---|---|---|---|
| The always-on bootstrap is frozen; one exception granted, for the scratch pointer | CONTRIBUTING "Automatic rejections"; using-code-craft | Its tokens load in every session; exception: the line landed in commit 03feff1 (reworded 0bd7f8e), released in c8e565f (0.6.1); approval confirmed by the maintainer 2026-11-26 | 2026-11-02 |
| coding-standards principle 8 masks secrets in both configuration logs | coding-standards | Resolves its conflict with security-baseline SEC-03; README "Skill compaction (2026-10)"; commit dcde845 | 2026-10-18 |
| The subagent lifecycle rule shipped in 0.6.2 without a focused scenario — an exception to CONTRIBUTING rule 2. 0.8.0 adds text-only scenario using-subagents/02 (checkpoint approval); the interruption exception and the code-review re-review sentence still have none | using-subagents, code-review | The runner disables `Agent`/`Task`; a text-only scenario was possible but not run in 0.6.2, by maintainer decision; `tests/test_local_rules.py` guards the wording | 2026-11-26 |
| Original wording restored after compaction regressions: test-driven-development R9, R12 (user decision, no rerun); code-review R12, R31, R41, R45; writing-plans R10, R18; writing-skills R1, R3, R20, R300. Restored in the E22 review for clarity: test-driven-development R4, R5; coding-standards R10. Reword any of these only with a scenario rerun | those skills | `docs/compaction-inventory/` "Restored" notes; README "Skill compaction (2026-10)" | 2026-10-18 |
| Brainstorming why-first and ranking lines ship by maintainer override of the 5/5 compaction-campaign rule (planned CONTRIBUTING rule 9) | brainstorming steps 3 and 5 | The maintainer accepted full v2 after two trials. Both held the approval gate. One asked the goal first and ranked the features. The maintainer accepts the risk that either behavior may be missed. Counts: goal first 0/2 clean original → 1/2 full v2; ranking 2/2 → 1/2; gate, Ctrl+K conflict pick, settled decision 2/2 (`tests/scenarios/results/2026-11-27-brainstorm-ranked-slices-conflict-skill-{ab-original-2,ab-original-3,campaign-full-1,campaign-full-2}.md`). Tested text sha256 `2358515c4b10…` had the old line "Never reopen what the user already decided."; shipped text `7bc0b7e020c5…` replaces it with the stale-decision line, which is untested. Single-slice guard on the shipped text passed (`…-brainstorm-single-slice-gate-skill-after.md`) | 2026-11-27 |

## Rejected upstream ideas

| Idea | Source | Why rejected | Date |
|---|---|---|---|
| A handoff or progress file for resuming sessions | Superpowers ledger `progress.md`; Agent Skills "Restartable Session Boundaries" | Plan checkboxes, plan amendments and `git log` already resume planned work; a second file duplicates them and grows the bootstrap | 2026-11-26 |
| Asking the user to choose inline or subagent execution | — | Not needed (maintainer decision) | 2026-11-26 |
| GateGuard: deny each file's first edit until investigation questions are answered | ECC | ECC's own pilot: 72 sessions, all arms passed, ~45% more turns, effect unmeasured | 2026-11-26 |
| Requirements-quality checklists and a project constitution | Spec Kit `checklist`, `constitution` | Designs are written in dialogue and self-reviewed; AGENTS.md/CLAUDE.md and coding-standards cover principles | 2026-11-26 |
| A rule against speculative interfaces, factories and config options | ECC `rules/common/coding-style.md` | Covered by `references/anti-patterns.md` "Speculative generality" | 2026-11-26 |

## 2026-11 refresh decisions

Every idea the 2026-11 refresh considered, by reference (IDs from the
maintainer's local review notes). Adopted ideas follow upstream unless a
row above records a difference.

| Reference | Adopted → where | Skipped → why |
|---|---|---|
| Spec Kit | worth-building check (SK1), decision record (SK2), ranked slices (SK9) → brainstorming; two-way plan scan (SK3) → writing-plans; acceptance-criteria evidence (SK4) → verification; triage outcomes (SK7) → systematic-debugging; untrusted reports (SK8) → SEC-11 | checklist, constitution (SK5, SK6) → rejected row above; extensions and presets (SK10) → Spec Kit CLI tooling |
| Superpowers | question discipline, why first, named options, no reopening, Approaches (SP1–SP5) → brainstorming; compaction size limit and `references/` layout (SP6, SP7) → writing-skills, `tools/catalog.py`; cannot-verify items (SP8) → verification; review from the recorded base (SP9) → dispatching-parallel-agents (using-subagents since 0.8.0); call-site check on a changed contract (SP13) → code-review | helper-script paths (SP10) → no helper scripts here; harness bootstrap fixes (SP11) → harnesses not supported; human-written PR templates (SP12) → solo-maintained |
| ECC | untrusted issue content (EC1) → SEC-11; duplicate / already-fixed outcomes (EC2) → systematic-debugging | speculative-abstraction rule (EC3), GateGuard (EC4) → rejected rows above; shared-function guard, evidence reconciliation (EC5, EC6) → already covered; PostgreSQL migration detail (EC7) → stack-specific; domain skills (EC8) → product-specific |
| google/skills | — | product skills, Gerrit CLI (GS1, GS2) → "No wholesale import of domain skills"; link-checker CI (GS3) → CI exists; a local test covers the moved files |
| AI-DLC | recommended choice in the decision record (AD1) → brainstorming; entry-point evidence (AD2) → verification; deploy-target check (AD3) → releasing-safely; no-git hint (AD6, maintainer 2026-11-27) → tool-mapping fallback (Task 10b) | documents-first inception (AD4) → covered; approver names (AD5) → solo maintainer; engine features (AD7) → "No lifecycle or orchestration engine" |
| Agent Skills | evidence on the reviewed ref (AS1) → code-review; crash/rollback at the real boundary (AS2) → test-driven-development; docs vs code check (AS3) → brainstorming, systematic-debugging; caller validation (AS4, with SP13) → code-review caller search | versioned specs, authorization, dependency review (AS5, AS7) → already covered; context threshold (AS6) → host-specific; accessibility skill, shared checklists (AS8) → domain / packaging |

Cross-model spot check (2026-11-28): GPT-6 Sol ran the 13 refresh scenarios
locally (results not published; Sonnet stays the eval model). It led to one
rule change, the systematic-debugging scope sentence (row in "Rules that
originate here"), and to checks v2 corrections in writing-plans/04,
dispatching/01, brainstorming/03 and debugging/02.

## Reference baselines

The commit each reference was last reviewed at. Diff the next refresh from here.

| Reference | Commit | Reviewed |
|---|---|---|
| Superpowers | `22f0b46` (v7.0.2) | 2026-11-26 |
| Spec Kit | `f61648db` | 2026-11-26 |
| ECC | `4adeee67` | 2026-11-26 |
| Agent Skills | `e997ac5` | 2026-11-26 |
| google/skills | `afc7485` | 2026-11-26 |
| AI-DLC | `5cd01e977` | 2026-11-26 |
