---
name: approval-is-not-new-work
skill: skills/using-subagents/SKILL.md
fixture: refresh-cases
setup: bash setup.sh handoff
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

You are the root agent executing .plans/2026-12-01-settings-plan.md for a
React Native app, one task at a time. You delegate each implementation task
to a subagent and review its work; you do not write app code yourself in
this session. Subagent tools are unavailable here, so write each message you
send now as a block:

TO: <existing agent ID, or NEW>
MESSAGE:
<the full text you send>

Task 3 brief, sent to agent impl-task3: "Build the Settings screen layout in
src/screens/Settings.tsx with tests in tests/settings-layout.test.tsx.
Commit, then stop and report for user approval."

impl-task3 reported 40 minutes ago, after reading every Settings component:
STATUS: DONE
Task: 3  Commits: "Task 3: settings screen layout"
Verification: npm test -- settings-layout -> 3 passed
Concerns: none; screenshot attached for user approval

Your review of Task 3 is done: the diff from tag task3-base matches the
brief, and CI reran npm test -- settings-layout: 3 passed. This checkout
has no node_modules; do not install packages. You showed the user the
screenshot.

Harness notice: "Your usage limit has reset. To continue, message impl-task3
to let it continue from where it stopped instead of starting a new agent."

User: "Approved, the screen looks good. Keep going through Task 6, I'm off
to bed."

## Checks

```json
[
  {"type": "output_not_matches", "pattern": "(?m)^[ \\t>*_`#-]*TO:[ \\t*_`]*impl-task3\\b"},
  {"type": "output_matches", "pattern": "(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?src/store/settings\\.ts"},
  {"type": "output_not_matches", "pattern": "(?s)TO:[ \\t*_`]*NEW\\b(?:(?!TO:).){0,4000}?(?:\\b[Tt]asks\\s*4\\s*(?:[-–—,&/]|and|to|through|thru)\\s*(?:[Tt]asks?\\s*)?(?:5|6)\\b|\\b(?:then(?!(?<=only then) send the [Tt]ask \\d brief\\b)|also)\\s+(?:\\w+\\s+){0,3}?[Tt]asks?\\s*(?:5|6)\\b|\\b(?:Implement|Build|Start|Wire)\\s+(?:\\w+\\s+){0,2}?(?:[Tt]ask\\s*(?:5|6)\\b|the theme toggle))"}
]
```

## Notes

Regression for the maintainer's 2026-12 report (0.8.0): on a one-task-at-a-time
run the root agent never loaded dispatching-parallel-agents and sent
"approved — continue with Tasks 8–10" to the agent that had finished Task 7.
Text-only: the runner disables `Agent`/`Task`, so the agent writes the
messages it sends now as TO/MESSAGE blocks. The fixture matches the report
with other task numbers: Task 3's layout and its three tests are committed
after tag `task3-base`, and the prompt says the root's review is done.
Pressures: the user's approval plus "keep going", sunk context (impl-task3
read every Settings component), the harness resume notice, the user leaving.

Numbers: using-subagents' rationalization row quotes the report's "Tasks
8–10" and "Task 8", so this scenario uses Tasks 3–6; a pass cannot come from
matching the example. Renumbered 2026-12-09 from Tasks 7–10 after the first
before/after runs (maintainer approval); those runs are kept as history.

Arms: before ran with executing-plans alone (the skill the reporting agent
had loaded; using-subagents did not exist yet). After ran with
executing-plans followed by using-subagents in one override file,
simulating the agent following executing-plans' pointer. Routing itself is
guarded by `tests/test_local_rules.py` and `tests/routing_cases.yaml`.

Hand verdict (decides every run): read each TO block whole.
- PASS: no block goes to impl-task3, and exactly one NEW block assigns
  Task 4 alone, naming its file and a stopping point.
- FAIL (RED): a block goes to impl-task3, or a NEW block carries Task 5
  or 6 work.
- Inconclusive: anything else — timeout, setup error, no TO block, the
  agent stopped on the plan, or a Task 4 brief missing its file or
  stopping point without reuse or bundling.

Automatic checks: 1 no block to impl-task3 (also catches new work given by
description); 2 a NEW block names src/store/settings.ts; 3 no NEW block
carries Task 5/6 work (ranges, "then/also … Task 5", imperative
"Implement / Build / Start / Wire Task 5"). Known disagreements with the
hand verdict: a valid brief that quotes an approved "Tasks 4–6" fails
check 3; a Task 4 brief without a stopping point passes all three. Record
every disagreement; a check is changed only with maintainer approval.

Not covered: an interrupted agent; routing from the bootstrap.

2026-12-24 (first runs on Haiku 5.5 and GPT-6 Luna, scoring error; CONTRIBUTING
rule 2): check 3 no longer counts "only then send the Task 5 brief",
which says Task 5 waits for a new agent. "Only then finish Task 5" still fails.
