---
name: writing-skills
description: >-
  Use when creating or editing a skill within the code-craft suite, or when
  verifying that a new skill actually shapes agent behavior before shipping.
  Maintainer-scoped: not part of the seven-stage engineering workflow.
---

# Writing Skills

## Overview

**Writing skills uses tiered evidence for process documentation.**

Every change gets deterministic validation. New skills and behavior-shaping
edits also use one focused before/after scenario. Larger repeated campaigns
are optional release evidence.

**Core principle:** Match evidence cost to risk and test behavioral claims with
the smallest scenario that can disprove them.

**REQUIRED BACKGROUND:** You MUST understand test-driven-development before using this skill. That skill defines the fundamental RED-GREEN-REFACTOR cycle. This skill adapts TDD to documentation.

**Official guidance:** see references/anthropic-best-practices.md for Anthropic's skill
authoring best practices; this skill complements them with a TDD-focused approach.

## TDD Mapping for Skills

| TDD Concept | Skill Creation |
|-------------|----------------|
| **Test case** | Deterministic fixture or focused behavior scenario |
| **Production code** | Skill document (SKILL.md) |
| **Test fails (RED)** | Agent violates rule without skill (baseline) |
| **Test passes (GREEN)** | Agent complies with skill present |
| **Refactor** | Close loopholes while maintaining compliance |
| **Write test first** | Run baseline scenario BEFORE writing skill |
| **Watch it fail** | Document exact rationalizations agent uses |
| **Minimal code** | Write skill addressing those specific violations |
| **Watch it pass** | Verify agent now complies |
| **Refactor cycle** | Find new rationalizations → plug → re-verify |

New skills and behavior-shaping edits follow RED-GREEN-REFACTOR. Mechanical
metadata, description, link, typo, and routing-fixture changes use the
deterministic tier.

## When to Create a Skill

**Create when:**
- Technique wasn't intuitively obvious to you
- You'd reference this again across projects
- Pattern applies broadly (not project-specific)
- Others would benefit

**Don't create for:**
- One-off solutions
- Standard practices well-documented elsewhere
- Project-specific conventions (put in your instructions file)
- Mechanical constraints (if it's enforceable with regex/validation, automate it—save documentation for judgment calls)

## Directory Structure

```
skills/
  skill-name/
    SKILL.md              # Main reference (required)
    supporting-file.*     # Only if needed
```

**Flat namespace** - all skills in one searchable namespace

**Separate files for:**
1. **Heavy reference** (100+ lines) - API docs, comprehensive syntax
2. **Reusable tools** - Scripts, utilities, templates

**Keep inline:**
- Principles and concepts
- Code patterns (< 50 lines)
- Everything else

## SKILL.md Structure and Discovery

The `description` says when to use the skill, never its workflow:
agents follow a summary and skip the body. Use the fewest plain
sentences that change behavior. Before drafting the name, description
or structure, read `references/discovery.md`. Use a flowchart only for
a non-obvious decision or a loop an agent might leave early; before
drawing one, read `references/flowcharts.md`.

## Code Examples

**One excellent example beats many mediocre ones**

Choose most relevant language:
- Testing techniques → TypeScript/JavaScript
- System debugging → Shell/Python
- Data processing → Python

**Good example:**
- Complete and runnable
- Well-commented explaining WHY
- From real scenario
- Shows pattern clearly
- Ready to adapt (not generic template)

**Don't:**
- Implement in 5+ languages
- Create fill-in-the-blank templates
- Write contrived examples

## Evaluation tiers

Match evidence cost to the change; do not fan out agents by default.

| Tier | Required when | Command shape | Model calls |
|---|---|---|---:|
| Deterministic | Every skill change | `python3 -m tools.check` | 0 |
| Focused behavioral | New skill or behavior-shaping rule change | One scenario, one before and one after run | 2 maximum |
| Full campaign | Explicit release decision, unresolved variance, or user request | `--all --allow-many N`, chosen models and reps | Numeric budget required |

Description, metadata, link, typo, and routing-fixture changes stop after
the deterministic tier when structural, positive, and negative checks pass
and collision warnings are reviewed. Do not spend model tokens merely to
reconfirm a mechanical property.

When an intended skill or description change alters routing, update the
affected routing case with a rationale in the commit describing the
intended shift. This is the only sanctioned exception to the rule against
editing fixtures merely to recover a score.

For a behavior-shaping edit, choose the smallest scenario that reproduces
the failure. Run the current wording once, make the minimal edit, then run
the same scenario once with the edited wording. Runs are sequential; do not
dispatch a subagent fleet. Read both transcripts. A single sample is
focused evidence, not a statistical claim.

A full campaign is optional and never runs in CI. Use it only when the
release decision needs cross-model or repeated evidence. Calculate the
planned calls first, then pass that number as `--allow-many N`.

## The Iron Law (Same as TDD)

```
NO BEHAVIOR-SHAPING SKILL CHANGE WITHOUT A FAILING FOCUSED TEST FIRST
```

This applies to new skills and edits that change what a skill teaches.
Mechanical changes use deterministic RED/GREEN checks instead.

Write skill before testing? Delete it. Start over.
Edit skill without testing? Same violation.

**No exceptions for behavior-shaping edits:**
- Don't keep untested changes as "reference"
- Don't "adapt" while running the focused test
- Delete means delete

**STOP after writing any skill: complete its applicable evaluation tier
before moving to the next one.** Do NOT create multiple skills in batch
without testing each, or skip testing because "batching is more efficient".
Deploying without the applicable evidence is a quality failure.

## Testing All Skill Types

Test what the skill is for: pressure for discipline rules, application
for techniques, recognition for patterns, retrieval for references.
Scenarios and success criteria: `references/testing-skills-with-subagents.md`.

## Common Rationalizations for Skipping Testing

| Excuse | Reality |
|--------|---------|
| "Skill is obviously clear" / "I'm confident it's good" | Clear to you ≠ clear to other agents, and confidence is not evidence. Run the applicable tier. |
| "It's just a reference" | References can have gaps; deterministic checks still apply. |
| "Testing is overkill" | Use deterministic checks for mechanical changes and focused evidence for behavior. |
| "I'll test if problems emerge" / "Too tedious to test" / "No time to test" | Problems = agents can't use skill, and fixing a bad skill in production costs more than testing it. Test BEFORE deploying. |
| "Academic review is enough" | Reading ≠ using. Test application scenarios. |

**All of these mean: Complete the applicable tier before deploying.**

## Match the Form to the Failure

Before writing guidance, classify the baseline failure. The form that bulletproofs one failure type measurably backfires on another.

| Baseline failure | Right form | Wrong form |
|---|---|---|
| Skips/violates a rule under pressure (knows better, does it anyway) | Prohibition + rationalization table + red flags (see Bulletproofing below) | Soft guidance ("prefer...", "consider...") |
| Complies, but output has the wrong shape (bloated prompt, buried verdict, restated spec) | Positive recipe or contract: state what the output IS — its parts, in order | Prohibition list ("don't restate", "never narrate") |
| Omits a required element from something they already produce | Structural: REQUIRED field or slot in the template they fill in | Prose reminders near the template |
| Behavior should depend on a condition | Conditional keyed to an observable predicate ("if the brief exists, reference it") | Unconditional rule + exemption clauses |

**Why prohibitions backfire on shaping problems:** under a competing incentive ("make the prompt self-contained"), agents negotiate with "don't X". In head-to-head wording tests on dispatch-prompt guidance, the prohibition arm produced clearly more of the unwanted content than the recipe arm (fully separated distributions), and trended worse than even the no-guidance control — micro-test your own case rather than assuming, but never reach for the prohibition by default. A recipe leaves nothing to negotiate: the output matches the stated shape or it doesn't.

**Rules for whichever form you pick:**
- **No nuance clauses.** "Don't X unless it matters" reopens the negotiation — appending a single nuance clause to a winning recipe degraded it from consistent to noisy in the same wording tests. Express a real exception as its own conditional on an observable predicate.
- **Exemption clauses don't scope.** "This limit doesn't apply to code blocks" still suppresses code blocks. If part of the output must be exempt, restructure so the rule can't reach it.

## Bulletproofing Skills Against Rationalization

**Scope:** this toolkit is for discipline failures — an agent that knows the rule and skips it under pressure. For wrong-shaped output or omitted elements, prohibition-based bulletproofing backfires; use the forms in Match the Form to the Failure instead.

**Psychology note:** to apply persuasion techniques systematically, see
references/persuasion-principles.md for why they work — research foundation (Cialdini,
2021; Meincke et al., 2025) on authority, commitment, scarcity, social proof,
and unity principles.

Forbid each observed workaround by name, put observed excuses in a
rationalization table and a red-flags list, and add the violation
symptoms to the description. Worked examples, including the
letter-versus-spirit principle: `references/testing-skills-with-subagents.md`.

## RED-GREEN-REFACTOR for Skills

Follow the TDD cycle:

### RED: Write the smallest failing test

For new skills and behavior changes, run one focused scenario against the
current wording. Document exact behavior:
- What choices did they make?
- What rationalizations did they use (verbatim)?
- Which pressures triggered violations?

This is "watch the test fail" - you must see what agents naturally do before writing the skill.

Trigger-only and other mechanical changes use failing deterministic routing or
structure cases instead.

### GREEN: Write Minimal Skill

Write skill that addresses those specific rationalizations. Don't add extra content for hypothetical cases.

Run the same focused scenario once with the edited skill. The agent should now
comply. For a mechanical edit, rerun the deterministic check.

### REFACTOR: Close Loopholes

Agent found new rationalization? Add explicit counter. Re-test until bulletproof.

### Optional full campaigns

Focused before/after evidence is the default behavioral gate. When a release
decision needs statistical or cross-model evidence, run an explicit full
campaign:

1. Calculate calls across scenarios, arms, models, and repetitions.
2. Pass the total with `--all --allow-many N`.
3. Include a no-guidance control when attribution matters.
4. Manually read every flagged match; template echoes and quoted
   counter-examples can masquerade as hits.
5. Treat variance as a metric, not proof from any single sample.

**Optional campaign methodology:** See
[references/testing-skills-with-subagents.md](references/testing-skills-with-subagents.md) for:
- How to write pressure scenarios
- Pressure types (time, sunk cost, authority, exhaustion)
- Plugging holes systematically
- Meta-testing techniques

## Skill Creation Checklist (TDD Adapted)

**IMPORTANT: This checklist is MANDATORY for EACH skill. Create a todo for EACH
checklist item below.**

**RED Phase - Establish Evidence:**
- [ ] Add deterministic positive/negative routing or structure coverage
- [ ] For a new skill or behavior change, add one focused scenario
- [ ] Run the focused scenario once with current wording and record the failure

**GREEN Phase - Write Minimal Skill:**
- [ ] Name uses only letters, numbers, hyphens (no parentheses/special chars)
- [ ] YAML frontmatter with required `name` and `description` fields (max 1024 chars; see [spec](https://agentskills.io/specification))
- [ ] Description starts with "Use when..." and includes specific triggers/symptoms
- [ ] Description written in third person
- [ ] Keywords throughout for search (errors, symptoms, tools)
- [ ] Clear overview with core principle
- [ ] Address specific baseline failures identified in RED
- [ ] Guidance form matches the failure type (see Match the Form to the Failure)
- [ ] For behavior-shaping guidance, run the same focused scenario once after the edit and read both transcripts
- [ ] Code inline OR link to separate file
- [ ] One excellent example (not multi-language)
- [ ] Run `python3 -m tools.check`

**REFACTOR Phase - Close Loopholes:**
- [ ] Identify NEW rationalizations from testing
- [ ] Add explicit counters (if discipline skill)
- [ ] Build rationalization table from all test iterations
- [ ] Create red flags list
- [ ] Re-run the focused scenario only when closing an observed behavioral loophole

**Quality Checks:**
- [ ] Small flowchart only if decision non-obvious
- [ ] Quick reference table
- [ ] Common mistakes section
- [ ] No narrative storytelling
- [ ] Supporting files only for tools or heavy reference

**Deployment:**
- [ ] Commit skill to git and push to your fork (if configured)
- [ ] Consider contributing back via PR (if broadly useful)

## The Bottom Line

**Creating skills uses TDD where behavior changes and deterministic checks
where it does not.**
