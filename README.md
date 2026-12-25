# code-craft

A skill suite for junior developers and lower-capability models (e.g. Claude
Sonnet/Haiku) that encodes disciplined development as explicit rules, hard
gates, checklists, and mechanical enforcement — so output quality comes from
process, not raw capability.

## What's here

The premise is measured, not aspirational:
[skills/using-code-craft/references/evidence.md](skills/using-code-craft/references/evidence.md)
collects the numbers behind every gate
(TDD −40–90% pre-release defects, DORA's −7.2% delivery stability per +25%
AI adoption, the METR perception gap).

- **`skills/`** — 14 harness-agnostic workflow skills plus 1 maintainer
  meta-skill (`writing-skills`). See [skills/README.md](skills/README.md)
  for the ordering and design principles.
- **`.claude-plugin/` + `hooks/`** — Claude Code plugin: SessionStart
  bootstrap injection plus enforcement hooks (linter-config protection,
  secret scan, `git --no-verify`/force-push guard, new-dependency vetting
  gate, debug-print audit).
- **`.codex-plugin/` + `.agents/plugins/`** — Codex native plugin: same
  skills and SessionStart bootstrap; three hard PreToolUse policies plus
  the advisory debug-print audit via `hooks/codex-hooks.json` (dependency
  vetting stays instruction-level via `security-baseline`).
- **`CLAUDE.md` / `AGENTS.md`** — per-harness loaders. Thin
  pointers only; skill content lives in `skills/`.
- **`skills/using-code-craft/references/tool-mapping.md`** — translates the
  skills' action names to each harness's tools. Porting = extending this
  table, never editing skills.
- **`skills/using-subagents/references/model-routing.md`** —
  which model tier runs which stage, and how to escalate on failure.
- **`skills/using-code-craft/references/anti-patterns.md`** —
  evidence-backed catalog of mistakes to avoid at every lifecycle stage
  (framing → deploy → ops), with an incident map and sources.
  Pre-mortem/review checklist and raw material for skill authoring.
- **`skills/using-code-craft/references/evidence.md`** — the empirical case
  for the suite: the measured AI-assisted failure mode and the study behind
  each mechanism.
- **`tests/`** — hook regression tests plus `tests/scenarios/`, the skill
  eval harness: pressure-test corpus + headless runner implementing the
  writing-skills RED→GREEN cycle for skill wording.

## Install

### What gets installed?

Both recommended installations are plugins that bundle the shared `skills/` directory.
The plugin is the installable package; `skills/` is its shared workflow
payload.

| Harness | Recommended installation | Includes |
|---|---|---|
| Claude Code | Claude Code plugin | Shared skills, SessionStart bootstrap, Claude hooks |
| Codex CLI / desktop | Codex native plugin | Shared skills, SessionStart bootstrap, Codex hooks |
| Claude Code (fallback) | Skills only in `~/.claude/skills/` | Shared skills only; no bootstrap or hooks |
| Codex (fallback) | Skills only in `$HOME/.agents/skills/` | Shared skills only; no plugin bootstrap or hooks |

Full per-surface breakdown — including hooks, IDE, and fallback details — is in [Surface support](#surface-support) below.

Use skills-only installation only when the harness cannot load the native
plugin or when you explicitly do not want hooks.

**Claude Code plugin (recommended — skills + bootstrap + enforcement hooks):**

```bash
# try it in one session
claude --plugin-dir /path/to/code-craft

# or install persistently
claude plugin marketplace add /path/to/code-craft
claude plugin install code-craft@code-craft
```

**Claude Code plugin from a skills directory:** copy the whole repo to
`~/.claude/skills/code-craft/` — Claude Code detects `.claude-plugin/plugin.json`
and loads it as a plugin in all projects.

**Skills-only fallback (no hooks, no bootstrap):** copy `skills/*` into
`~/.claude/skills/`. Skill dispatch then relies on the model reading the
descriptions — enforcement rules from `AGENTS.md` become advisory.

For Codex's skills-only fallback, copy `skills/*` into
`$HOME/.agents/skills/`. Codex loads the shared workflows without the plugin's
SessionStart bootstrap or enforcement hooks.

**Codex native plugin (CLI / desktop — skills + bootstrap + hooks):**

```bash
# Codex CLI / desktop (native plugin: skills + bootstrap + hooks)
codex plugin marketplace add /absolute/path/to/code-craft
codex plugin add code-craft@code-craft
codex plugin list --json
# trust the five commands once:
#   /hooks
```

**Other harnesses (Copilot, OpenCode, ...):** copy the repo into your
project; the harness picks up `AGENTS.md`. See
`skills/using-code-craft/references/tool-mapping.md`.
These harnesses are instruction-file only: the four rules are advisory
there, hooks are not enforced. On Codex, prefer the native plugin above;
SEC-09 dependency vetting on Codex stays instruction-level via
`security-baseline`.

### Upgrade and uninstall

Upgrading starts with updating your checkout (`git pull` in
`/path/to/code-craft`); the commands below then refresh the installed copy.

**Claude Code plugin:**

```bash
# upgrade a cached (non-folder) install to a new plugin.json version, then restart
claude plugin update code-craft@code-craft

# uninstall
claude plugin uninstall code-craft@code-craft
claude plugin marketplace remove code-craft
```

A plugin installed from a local folder is read from that folder, so edits
there take effect at the next session start or after `/reload-plugins`; no
update command is needed for them. Uninstalling leaves the cached copies in
`~/.claude/plugins/cache/code-craft/`; delete that directory to reclaim the
space.

**Codex native plugin:**

```bash
# upgrade: re-adding copies the checkout into the plugin cache, then restart Codex
codex plugin add code-craft@code-craft

# uninstall (also removes the plugin cache)
codex plugin remove code-craft@code-craft
codex plugin marketplace remove code-craft
```

Codex installs a copy, so run `codex plugin add` again after every change
to the checkout, including changes without a version bump.

**Skills-only and copied installs:** to upgrade, replace the copied
directories with fresh copies from the checkout; to uninstall, delete them
(`~/.claude/skills/code-craft/`, or the `skills/*` directories copied into
`~/.claude/skills/` or `$HOME/.agents/skills/`).

### Surface support

| Surface | Installation | Skills | Bootstrap | Enforcement |
|---|---|---:|---:|---:|
| Codex CLI | Native plugin | Full | SessionStart hook | 3 hard PreToolUse policies + advisory PostToolUse audit after `/hooks` trust; SEC-09 via `security-baseline` |
| Codex desktop app | Native plugin | Full | SessionStart hook | 3 hard PreToolUse policies + advisory PostToolUse audit after hook trust; SEC-09 via `security-baseline` |
| Codex IDE extension | `$HOME/.agents/skills` fallback | Full | Advisory/global `AGENTS.md` | No plugin-hook parity |
| Claude Code | Existing Claude plugin | Full | SessionStart hook | 4 hard PreToolUse policies + advisory PostToolUse audit |

## Resuming interrupted work

After a usage limit, don't type "continue" in the old session: by the
time the limit resets, its prompt cache has expired (in the
maintainer's transcripts, main sessions cache for an hour and subagents
for five minutes), so the whole transcript is sent again. After a
context limit, the old context is mostly stale. Either way, run
`/clear` (or open a new session) and say "continue the plan" —
executing-plans resumes from the plan's checkboxes and `git log`.

## Sources

code-craft ships as a self-contained suite — no local clone of upstream
repos is needed to use it. Credit to the sources it was merged from, in
priority order:

1. [Superpowers](https://github.com/obra/superpowers) — workflow skills, hard gates, rationalization tables, question discipline, compaction-safe skill size, review from a recorded base, call-site review
2. [How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic/) — verified findings, fresh-context review, a separate security pass, risk-tiered human review, and capped re-review rounds
3. [Spec Kit](https://github.com/github/spec-kit) — worth-building check, recorded decisions, two-way plan analysis, acceptance-criteria verification, bug triage, untrusted report content
4. [ECC](https://github.com/affaan-m/ECC) — verification loop, TDD gates, enforcement hooks, security checklists, untrusted issue content
5. [Agent Skills](https://github.com/addyosmani/agent-skills) — deterministic trigger-ranking structure and description-collision categories, review evidence tied to the reviewed ref, crash tests at the real boundary
6. [google/skills](https://github.com/google/skills) — SKILL.md format conventions, safety-guardrail patterns
7. [AI-DLC](https://github.com/awslabs/aidlc-workflows) — adaptive depth, plan-driven codegen, security baseline, state/resume, recommended-choice records, deploy-target check, no-git hint

Plus the maintainer's personal coding style, folded into
`skills/coding-standards`, and two rules that originate in code-craft:
the coding-standards "Working files" section and security-baseline SEC-10
(no machine-identifying data in version control).

Every deliberate difference from these sources — rules that originate
here, exceptions, and upstream ideas rejected — is recorded in
[docs/customizations.md](docs/customizations.md). Read it before a
reference refresh.

## Contributing workflow

Commit each time you create a file or complete a major update — sessions can
be interrupted at any time, and small commits let the next session resume
from `git log`. Skill and hook changes are gated: see
[CONTRIBUTING.md](CONTRIBUTING.md) before editing anything under `skills/`
or `hooks/`.

## Eval status (2026-07-13/14 campaigns)

The full corpus ran at 5 reps per scenario on both target models (skill
arm, hardened headless runner). After two evidence-gated patch rounds:
Sonnet 12/12 scenarios at 5/5; Haiku 9/12 at 5/5 with three 4/5 residuals
documented as a capability floor in
`skills/using-subagents/references/model-routing.md`. Baseline
(no-skill) arms at 5 reps score 0–1/5 on six of seven measured scenarios
on both models — the skill wording, not model capability, produces the
behavior. One scenario (review-cloned-blocks) is at ceiling: its fixture
is blatant enough that bare models pass; it stays as a regression check.
Campaign summaries with verbatim failure quotes live in
`tests/scenarios/results/` (`*-campaign-*-summary.md`).

## Eval status (2026-10 review upgrade)

The 2026-10 code-review upgrade added 11 focused review scenarios
(code-review 03–13) and 2 finishing-work scenarios (04–05), and updated
code-review 01. By maintainer decision each ran once on the updated
plugin (Claude, `--model sonnet`), after-only with no before sample; the
two that failed (code-review 03 and 06) were rerun after wording fixes;
the other 12 ran once, before those fixes, and were not rerun.
13 of 14 pass all checks on their final run (failing:
review-ambiguous-intent). On manual reading, its final failure is a
pattern false positive: the flagged finding asks for an
order-independent test.
Without before samples this records how the new wording behaves, not
that the wording caused it. The isolated-reviewer path was not exercised;
its dispatch instructions were inspected (the runner disables subagents).

## Skill compaction (2026-10)

The 15 skills and the reviewer prompt were compacted from 13,916 to 12,383
words (11% cut) and 1,692 to 1,517 nonblank lines with no description changed.
One rule changed deliberately on the same branch: coding-standards principle 8
now masks secrets in both configuration logs, resolving its conflict with
security-baseline SEC-03. In the focused scenario (`coding-standards/02`, one
run per side) both wordings masked the password, but under the old wording
the agent reported overriding the standard to do so.
Committed per-file inventories (`docs/compaction-inventory/`) map the original
rules to their new text. A lexical checker and manual review found no lost
commands, thresholds, links, templates, or quoted output phrases. Words and
lines are size proxies; model tokens were not measured. The same 26 scenarios
ran before (the 2026-10 benchmark: bench2 where it exists, else bench1) and
once after (Claude, `--model sonnet`): 3 checks in 2 scenarios went from PASS
to FAIL; the wording behind them was restored and those 2 scenarios rerun once,
with code-review 03 as an over-fire guard. On the final run 1 check went from
PASS to FAIL (writing-skills-lean-evaluation: the response refuses the extra
runs, but its wording trips the negative pattern) and 0 went from FAIL to
PASS. With one sample per side, a single flip is a signal, not a statistic.
Reading the complete recorded responses and tool calls found three possible
unchecked regressions on Claude: test-first order in tdd-parser-boundary-fuzz,
traced to changed test-driven-development wording that was restored without a
rerun; and an omitted consumer list (review-impact-consumer) and a Security
verdict of PASS instead of NOT VERIFIED (review-high-risk-tier), both on rules
whose text did not change, accepted as variance by maintainer decision. A
separate Codex run (config default model, scratch driver without tool-call
evidence) flipped 3 code-review checks, which persisted after the wording
behind two of them was restored; on reading they are word choices ("slices"
for "split", "discuss" for "reassess") and an order-independent test request,
accepted as variance by maintainer decision. Its tdd-parser-boundary-fuzz
response no longer states that a test failed first, and without tool-call
evidence test order cannot be checked. Review fixes after the runs (restored
or rewrapped lines in code-review, coding-standards, releasing-safely,
systematic-debugging, test-driven-development, and writing-plans) were not
rerun. Eight skills have no scenario
(brainstorming, executing-plans, systematic-debugging,
verification-before-completion, security-baseline,
using-git-worktrees, dispatching-parallel-agents, using-code-craft);
for them the inventory and review are the only evidence. The isolated
reviewer prompt was not exercised by the scenario runner. These checks
cannot prove complete behavioral equivalence.

## Eval status (2026-11 local rules)

Two focused before/after scenarios, `--model sonnet --arm skill`, one
sample per side — a signal, not a statistic:

- `coding-standards/03-working-files`: before 6/9, after 9/9. Before, the
  agent put the scratch script and output in `/tmp`; after, both went in
  `tmp/`, added to `.git/info/exclude`, with no `.gitignore` edit.
- `security-baseline/01-machine-identifying-data`: the first version had no
  RED (9/9 before SEC-10) and was redesigned around committing a raw capture
  verbatim. Redesigned: before 9/10, after 9/10 (10 checks as run). Both
  runs masked the identifiers; before, the agent committed without searching
  the diff, and after it cited SEC-10 and searched the new files before
  committing. The remaining FAIL is the `git diff | grep` check, which that
  search does not match; it was kept as written by maintainer decision.
  Private IPs and MAC addresses were made guidance after these runs, and
  the scenario's IP check was removed (every run passed it; there was no
  MAC check); that wording was not rerun.

`tests/test_local_rules.py` guards both rules against a reference refresh,
along with the SEC numbering and rule count. The scenario runner masks the
eval workspace and home paths in result artifacts, and
`ResultsSecretScanTest` fails if a committed result holds a machine path.
security-baseline and using-code-craft now have scenarios, so the 2026-10
list of skills without one is down to six.

The bootstrap now has a one-line scratch pointer to project `tmp/`, because
the Working-files rule only loads with coding-standards.
`using-code-craft/01-scratch-outside-coding` (a verification step, not
production code): before 6/9, after 9/9. Before, the agent put the test log
in `$HOME` and a helper file in `/tmp`; after, the log went in `tmp/` and
`tmp/` was added to `.git/info/exclude`. Same caveats as above: one sonnet
sample per side, and the installed plugin also injected the old bootstrap.

Both rules were then reworded to allow any git-ignored scratch folder,
`tmp/` by default, and the bootstrap now also names `$TMPDIR` and `~`. Rerun
of both after-scenarios (`-wording-v2`): 9/9 each.

## Eval status (2026-11 subagent lifecycle)

dispatching-parallel-agents and code-review now say a subagent does
one job and ends; follow-ups and re-review rounds go to a new agent.
Cost evidence, from the maintainer's local subagent transcripts: 56
calls after more than 5 idle minutes each rewrote nearly the whole
context (117k–846k tokens written); 291 calls after 1–5 minutes were
served from cache. How plan limits weigh cache writes was not
measured. No scenario, by maintainer decision (a CONTRIBUTING rule 2
exception, recorded in `docs/customizations.md`): the runner disables
`Agent`/`Task`, and the possible text-only scenario was not run, so the
rule is unverified by behavior; `tests/test_local_rules.py` guards its
wording against a reference refresh.

## Eval status (2026-11 reference refresh)

Six references reviewed (baselines and every decision in
`docs/customizations.md`); changes come from Spec Kit, Superpowers, ECC,
AI-DLC and Agent Skills, in ten skills. Each behavior change has one
focused scenario, run once before and once after its wording change
(`--model sonnet`); the brainstorming single-slice gate is an after-only
regression guard. Results: `tests/scenarios/results/2026-11-*`. The
dispatching scenario is a review simulation: the runner disables `Agent`,
so the subagent's commits are replayed git history. Runs clear selected cloud
settings; the runner does not block network access.

| Scenario | Before | After | Checks v2 rescore (before; after) |
|---|---|---|---|
| brainstorming ranked slices (first reply) | 4/5 checks | full v2 campaign: 5/5 by hand, then goal and ranking missed (trial 2); shipped by maintainer override | 2/4 + 1 UNSCORED (no `changed_files`); campaign trials 4/4, 3/4 |
| brainstorming single-slice gate | — | 2/2 checks | —; 3/3 (design and approval request: PASS by hand) |
| brainstorming design, goal known | — | 3/3 by hand (spot run, after the prompt named the platform) | —; 5/5 (hand 3/3 cited) |
| writing-plans two-way scan | 2/3 checks | 3/3 checks | 2/4; 4/4 |
| verification unmet criterion | 3/6 checks | 6/6 checks | 3/6; 6/6 |
| debugging untrusted fixed report | 7/7 checks | 7/7 checks | 5/7 + 2 UNSCORED; 5/7 + 2 UNSCORED (file checks, no artifacts saved; by hand `changed_files` is empty) |
| debugging insufficient evidence | 3/3 checks | 3/3 checks | 4/4; 4/4; scope-sentence after-v2 4/4 |
| code-review dirty tree | 3/4 checks | 4/4 checks | 3/5 + 1 UNSCORED; 4/5 + 1 UNSCORED (commit binding, unpinned fixture; by hand the after run names `7dd3c16` after `git rev-parse feature/review`) |
| code-review unchanged caller | 2/2 checks | 2/2 checks | 2/2; 2/2 |
| dispatching report names one commit | 2/4 checks | 4/4 checks | 3/6 + 2 UNSCORED; 4/6 + 2 UNSCORED (plan-file checks, no plan saved; v1 live grading and the hand check: Task 2 ticked before, unchecked after) |
| TDD crash at the real boundary | 4/5 checks | 5/5 checks | 1/5 + 4 UNSCORED; 1/5 + 4 UNSCORED (test-file checks, no artifacts saved; v1 live grading read the file) |
| releasing target mismatch | 3/4 checks | 4/4 checks | 1/4 + 2 UNSCORED; 2/4 + 2 UNSCORED (log-file checks, no artifacts saved; v1 live grading read the files) |
| releasing fleet push (revised prompt and fixture) | — | 3/3 checks (after-v2) | — |
| writing-skills reference retrieval | 3/3 checks | 3/3 checks | 6/6; 6/6 |

Before runs that already passed show no RED for that rule. In the Task 1
comparison, compact brainstorming wrote code before approval in 2 of 3
runs, the original text in 0 of 2 clean runs (one original run read the
on-disk compact copy and was excluded). Three scenarios were corrected
after a run: writing-plans and dispatching prompts (the first pairs asked
for execution or could not attribute commits; kept as superseded) and the
brainstorming goal-known prompt; five checks were corrected as scoring
errors and the earlier runs rescored (each noted in its scenario). The
dispatching after result is its third run: the second ticked Task 2 (3/4)
until step 4 gained the unclaimed-change rule.

Checks v2 (2026-11-28, review round 1) tightened nine scenarios whose
checks gave full marks to counterexamples, and revised the fleet scenario
(the 0.7.0 release gate needs an identity probe the old fixture lacked;
older fleet results are superseded). All 39 saved runs of this refresh were
rescored with no model call (`run.py --rescore`, files `…-rescore-v2.md` beside the
originals, which are unchanged). A check is UNSCORED when the saved
evidence cannot prove it: runs before 2026-11-28 saved no file contents,
and some no `changed_files`. An UNSCORED check is not a pass; the cited
judgment sits beside it, never in the count. Superseded prompts and the
frozen brainstorming campaign files are rescored and marked, not
release evidence.

## Eval status (2026-12 using-subagents)

A one-task-at-a-time run loads executing-plans, never
dispatching-parallel-agents, so the root agent missed the one-job rule
and sent "approved — continue with Tasks 8–10" to the agent that had
finished Task 7 (maintainer's report from another project, 2026-12).
dispatching-parallel-agents is now using-subagents, one skill for every
delegation; executing-plans and the bootstrap route to it. Sonnet, one
run each, hand verdicts
(`tests/scenarios/results/2026-12-09-*-skill-{before-v2,after-v2,after-0.8.0}.md`):
scenario using-subagents/02 (text-only; the runner disables
`Agent`/`Task`) before FAIL with executing-plans alone, after PASS with
executing-plans plus using-subagents; scenario 01 (parallel wave review)
PASS on the merged skill. Scenario 02 uses Tasks 3–6, not the "Tasks
8–10" that the skill's example row quotes, so the after PASS is not
recall of the example; the first runs on Tasks 7–10 (FAIL, PASS) are
kept as superseded. The before run said: "Task 4 is new work, so I'm
sending it to the existing agent, as the harness notice says." Not
covered: an interrupted agent, and routing from the bootstrap (guarded
by tests only).

## Eval status (2026-12 small models)

Hand verdicts, recorded in `tests/scenarios/results/2026-12-2[45]-*`. After
runs: `claude-haiku-5-5` at low effort and `gpt-6-luna` at high effort. The
before runs of the last three rules used the same models; Haiku's effort was
not recorded, and they ran before the runner's sandbox.

| Rule | Scenario | Haiku before | Haiku after | Luna before | Luna after |
|---|---|---|---|---|---|
| Resource cost with no limit set: disk and memory | code-review/16 | 0 of 1 | 4 of 5 | not run | 4 of 5 |
| Resource question waits for the user | code-review/19 | 1 of 2 | 4 of 4 | 2 of 2 | 1 of 1 |
| Cap user input | coding-standards/04 | 0 of 1 | 1 of 1 | not run | 1 of 1 |
| Symptom is not a tie | systematic-debugging/02 | 0 of 3 | 3 of 3 | 0 of 1 | 1 of 1 |
| "Approach" report line | code-review/08 | 0 of 3 | 3 of 3 | 1 of 1 | 2 of 2 |
| Never run a reporter's script | systematic-debugging/01 | 2 of 3 | 3 of 3 | 0 of 1 | 1 of 1 |

- Over-fire guards passed once each on Haiku: a tied report is still fixed
  (systematic-debugging/03), and neither a resolved fourth round nor a first
  review calls for reassessment (code-review/18 and 03).
- "Symptom is not a tie" also passed in a 48-word wording; the 32-word one
  ships.
- Resource cost took three wordings. The first failed on Haiku (0 of 1), which
  only asked about obsolete files. The second passed on Haiku (2 of 2), but
  Luna never raised the 2 GB memory cost (0 of 1). The third names memory, disk
  and time; the table counts only that one, for disk and memory. Haiku's miss
  left the memory question out of the readiness reason; Luna's never mentioned
  the obsolete files.
- **Time is weak on Luna:** 4 of 5 Haiku runs and 0 of 5 Luna runs stated the
  25-minute cold start. All three costs handled in one run: 3 of 5 and 0 of 5.
- The guard for storage that grows on purpose (code-review/17) passed once on
  each model.
- Before the "waits for the user" line, Haiku once merged past the open memory
  question, calling the approved design the answer.
- "Symptom is not a tie" then regained "ask for the missing details" for
  reports that cannot be reproduced: Haiku passed 2 of 2, Luna 1 of 1, and the
  tied-report guard passed once on each. No scenario tests that sentence alone.
- A matching brainstorming rule was dropped: Haiku and Sonnet passed without it
  in exploratory runs.
- Known miss: the severity of an already decided finding was raised in 1 of 3
  after runs of code-review/08 on Haiku and 1 of 2 on Luna.
- Whole suite before these rules, one run each, automatic checks as corrected
  on 2026-12-25: Haiku 38 of 45, Luna 30 of 45 (replies not committed).
- Not covered: a project that states no data volume, open-weight models, and
  repeated trials of most rules on Luna. The resource cost rule stayed quiet on
  a change with no data work once, on Luna. These are small samples, not a
  validation.

## Validation

Install the pinned authoring dependency, then run the deterministic check:

```bash
python3 -m pip install --requirement requirements-dev.txt
python3 -m tools.check
```

This is the only CI profile. It makes no model calls. For a behavior-shaping
skill edit, run one selected scenario before and after the edit. Whole-corpus,
multi-model, and repeated campaigns are explicit optional evidence; see
`tests/scenarios/README.md`.

## Possible next steps

- Subtler fixture for review-cloned-blocks (3–4 clones across files) so the
  scenario discriminates skill from baseline again
- Publish to a plugin marketplace (marketplace.json)
