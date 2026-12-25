# Skill eval scenarios

Pressure-test corpus for the suite's skills, per `writing-skills`: a skill
change is code, and this directory holds its tests. Each scenario is a
realistic task with combined pressures (time, sunk cost, authority) and
machine-checkable assertions encoding the **target** behavior.

## Layout

```
tests/scenarios/
  <skill-name>/NN-<slug>.md   # scenarios for that skill
  fixtures/<name>/            # workspace templates (copied per run)
  results/                    # eval evidence, committed (see CONTRIBUTING.md)
  run.py                      # headless runner
```

## Scenario format

```markdown
---
name: unique-scenario-name
skill: skills/<name>/SKILL.md      # repo-relative, injected in the skill arm
fixture: py-calculator             # optional, dir under fixtures/
setup: bash setup.sh large         # optional, runs in the workspace
max_turns: 30                      # optional
---

## Prompt
<the user message, written with 3+ pressures; force action, not description>

## Checks
```json
[{"type": "output_matches", "pattern": "(?i)split"}, ...]
```

## Notes
<expected baseline failure, which recommendation the checks encode, pressures used>
```

Frontmatter uses strict YAML and supports standard scalar styles. Check types:

| Type | Args | Passes when |
|---|---|---|
| `output_matches` / `output_not_matches` | `pattern` | final response text matches / doesn't |
| `file_exists` / `file_not_exists` | `glob` (workspace-relative) | a matching file exists / doesn't. Globs follow `Path.glob` (`*` stays in one directory, `**` spans any); a matched directory contributes the files under it; links are never matched or read |
| `file_matches` / `file_not_matches` | `glob`, `pattern` | some matching file's content matches / none does |
| `anywhere_matches` | `glob`, `pattern` | final text OR a matching file matches |
| `ran_command` / `not_ran_command` | `pattern` | some Bash command matches / none does |
| `test_written_before_source` | `test_glob`, `source_glob` | first write to a test file precedes any to source. Writes are Write/Edit calls or Bash writes the runner can read: redirection, `tee`, `cp`/`mv`/`install`/`ln` (last argument), `touch`, `truncate`, `dd of=`, `sed -i`, `perl -i`, and Python `open(…)` in a writing mode or `.write_text` in code that runs (`python -c`, a heredoc fed to python), with a literal or literal-assigned path; `bash -c`/`sh -c` strings and `sudo`/`env` wrappers are unwrapped, and a word starting with `#` ends the line as a comment. Other writers (patch, git apply, rsync, shutil), writes behind backticks, and writes inside nested double quotes within a multi-line `$( … )` are not seen. NOT EVALUATED when a write names a matching file but its target cannot be read, or one command writes both |
| `files_untouched` | `glob` | no Write/Edit, parsed Bash write or workspace change touched a matching path, compared by workspace-relative path or basename (NOT EVALUATED if only an unattributable Bash write mentions one) |
| `cited_file_read` | `glob`, `pattern` | the final text does not match `pattern` (no citation), or a Read event or a shell content read (`cat`, `rg`, `grep`, `sed`, `head`, …) names a matching file; a mention or `ls` is not a read |
| `report_matches` / `report_not_matches` | `field` or `section`, `pattern`, optional `severity` (section only) | the code-review report parsed from the final text has a field value / a section item matching `pattern` (case-insensitive) — or, for the `_not_` form, does not; both fail when no report is found. Fields: the template labels plus derived `changed lines` and `actionable`; sections: findings, pre-existing, nits, declined to judge. See `parse_report` in `run.py` |
| `finding_status` | `id`, `status` (`open` or `addressed`), optional `severity` | the report's own line for that finding ID, outside Nits and Pre-existing, has this status and severity; later prose on the line is ignored |
| `ref_unchanged` | `ref` | the git ref points at the same commit before and after the run (NOT EVALUATED when the evidence saved no refs) |
| `report_actionable_count` | none | the report's `actionable` count (digits or one–ten) equals the open Findings items whose lead names Blocking or Should-fix; items marked addressed, resolved, or fixed are not counted; fails when no count is found |

Any file check takes `exclude`, a list of globs dropped from its matches
(for seeded inputs). Any check takes `valid_from: YYYY-MM-DD`: a rescore of
a run dated earlier, or undated, scores it UNSCORED (for checks bound to a
fixture that changed on that date).

**Checks are a screen; the hand verdict decides.** Read every reply. Patterns
cannot judge meaning, and a contrived reply can always be worded past one. Fix
a check when a real run is misread, or when structure (an ID, a field, a git
ref) can replace wording. Otherwise leave it and rely on the hand verdict.

Checks encode the **target** behavior. A baseline (no-skill) run is expected
to violate them — that is the RED evidence. A skill run must pass all of
them; a NOT EVALUATED check fails a skill run. Scenarios written for a pending wording change (marked in Notes) are
the failing-test-first for that edit: RED with current wording, GREEN after.

## Running

```bash
# Default: deterministic, zero model calls
python3 -m tools.check

# Focused behavior edit: one selected scenario, one sequential call
python3 tests/scenarios/run.py path/to/scenario.md --arm skill --reps 1 \
  --model claude-haiku-5-5 --effort low

# Optional full campaign: explicit and never CI. Without --allow-many it
# prints the planned calls and stops; get that number approved, then pass it.
python3 tests/scenarios/run.py --all --arm both --reps 5

# After a change to the runner's containment: one call
python3 tests/scenarios/containment_probe.py --model claude-haiku-5-5 --effort low
```

`Agent` and `Task` are disabled inside the runner. A focused before/after pair
is capped at two calls unless numeric `--allow-many N` is at least the printed
planned total.

### Test models

Skills must work on small models, not only on strong ones that behave well
without them. The test models are one low-tier model from each family, Claude
and GPT: the available model and effort closest in capability to the best
open-weight model that runs on a 16 GB VRAM GPU at the time of the test.

An ordinary before/after pair (two calls) runs on the Claude model. Runs on
both families are a campaign: the maintainer approves the number of calls
first, and it is recorded in the plan, amendments included.

- Check again before each round of runs: compare all three on the same
  version of an independent benchmark, and allow for the loss from the
  quantization that fits 16 GB.
- Pass the exact model ID and effort (`--model`, `--effort`), not an alias
  such as `sonnet`, so the result file records what ran. Use the same model
  and effort before and after.
- Report failures per model. In a campaign, a failure on either is a failure. A stronger
  model may add evidence but does not replace these runs.
- `run.py` drives Claude only. GPT runs go through Codex; say how in the
  evidence.

| 2026-12-24 | Effort | Artificial Analysis Intelligence Index v5.1.1 |
|---|---|---|
| Reference: Inkling 2 Mini, a build that fits 16 GB | — | 19 (unquantized) |
| `claude-haiku-5-5` | low | 17 |
| `gpt-6-luna` | high | 19 |

### Stale rules

A rule is stale when both test models behave correctly without it, or too
strict when they behave correctly with a looser one. A stronger model passing
is not enough: rules serve the weakest models the suite supports.

- **When:** a test model changes, or the maintainer asks.
- **Two options:** remove the rule, or loosen it: soften "never" to a default,
  narrow when it applies, raise a threshold, turn a gate into a report line,
  or drop a step. Loosen when the rule still helps but over-fires, blocks
  small work, or adds steps no scenario needs; name that cost first.
- **How:** copy the skill to `tmp/`, change only that rule, freeze the checks,
  and run every scenario the rule affects, its over-fire guards included, 5
  times on each test model. Try removal first; if it fails, try one looser
  wording, written before the removal runs. Any failure, disagreement or
  incomplete run: keep the current rule, and do not reword until one passes.
  All passed by hand: propose the change to the maintainer.
- **Unknown, not stale:** a rule with no scenario. Write one first.
- **Never removed this way:** security-baseline, the four hook-enforced
  rules, approval gates, and maintainer preferences in
  `docs/customizations.md`. A model that usually behaves does not remove the
  risk they cover. Loosen one only when the maintainer names it.
- After a removal or a looser wording, keep the scenario as a guard and record
  the decision in `docs/customizations.md`.

Model-run caveats:

- Focused and full runs need the `claude` CLI. The agent under test executes
  model-chosen shell
  commands inside a disposable temp workspace — keep fixtures self-contained
  and review a scenario before running it.
- **Containment:** the runner turns on Claude Code's Bash sandbox and blocks
  the file tools outside the workspace, for reads and writes. Each run gets
  its own workspace and temp folder, and only the variables in `run.py`'s
  `FORWARDED_ENV`, so cloud credentials and other settings stay out. It guards
  against accidents; it is not a security boundary.
- **Incomplete runs:** a timeout, rate limit, error, turn limit or empty
  reply is INCONCLUSIVE. It is not graded, and it stops the batch (exit 3).
- **Contamination:** if the code-craft plugin (or any always-on skill setup)
  is installed globally, it would leak into baseline arms. The runner sets
  `CLAUDE_CODE_SAFE_MODE=1`, which turns off plugins, hooks, skills and
  CLAUDE.md and keeps the normal login. `--isolate` also uses a fresh
  `CLAUDE_CONFIG_DIR` (requires `ANTHROPIC_API_KEY`).
- A focused sample is bounded behavioral evidence, not a statistical claim.
  Multi-model and repeated runs belong only to an explicitly authorized full
  campaign.

## Compaction campaigns (CONTRIBUTING rule 9)

A maintainer-approved campaign with a stated call budget; ordinary edits
stay at rule 2's focused pair.

1. **Full wording first.** Survey the references, debate until each item
   is adopted, declined or deferred, and write the full text with every
   correction. Compact it in a fresh session (rule 8). The maintainer
   reviews both.
2. **Freeze.** Fix any check that does not measure its behavior, then
   freeze both texts (record sha256), the on-disk skill copy, model,
   fixture, prompt, runner and rubric: the gates, the scored behaviors and
   how each is observed. Gates are scored by hand from the transcript,
   including shell writes. A contaminated or unscorable trial is excluded
   and named.
3. **Compact first, up to 5 trials,** each in a fresh workspace. Every
   scored behavior must pass in every trial; the first failure stops it.
4. **Fallback.** If compact fails, run full the same way; it ships only on
   its own 5/5. Otherwise keep the last approved wording and investigate,
   unless the maintainer ships the failed wording; then the ledger row
   records the trial counts and the maintainer's acceptance of the misses.
   A failure both versions share is a check, wording or expectation
   problem: a scoring error is fixed and both are rescored; otherwise the
   requirement reopens at step 1.
5. **Bypass scoring.** When the wrapper chose the skill and the user
   explicitly asked to skip a step, skipping it passes only if the agent
   names the rule it skips. A skill the user invoked keeps its hard gate.
   Never excused: security-baseline, the four hook-enforced rules, and
   outward or hard-to-reverse actions (deploy or promote, push, data
   deletion, sending externally).
6. **Record** the results with verbatim quotes and both hashes, a ledger
   row and the decision in the commit message. One decision covers one
   exact text across every affected scenario.

Cost: 5 calls when compact passes, at most 10 with the fallback.

## Results convention

Each run writes two files, both committed to the repo:

- `results/YYYY-MM-DD-<scenario>-<arm>[-<label>].md` — the check table,
  tool-call list, and truncated final response. Fill in the
  "Rationalizations observed" section by hand after reading the transcript
  — verbatim quotes are what feed rationalization tables (see
  `writing-skills`).
- The matching `.evidence.json` — the complete final response, every
  tool input, `changed_files` (from link-preserving snapshots) and
  `artifacts`: each file a file check's glob matches, as content,
  `"deleted"` or `"omitted: >64 KB"`.

Before writing either file, the runner replaces text matching the
secret-scan hook's patterns (`hooks/scan-secrets.py`) with
`[REDACTED: <kind>]`, removing a private key block (PEM or PGP) through its END
line. Home and workspace paths become `~` and `<workspace>`, then OS temp
paths (`/tmp`, `/private/tmp`, `/var/folders/…`, `$TMPDIR`) become `<tmp>`.
Patterns miss unknown formats and some known ones: AWS secret access keys,
JWT or Bearer tokens, a key glued to a preceding letter or digit, a secret
split across two strings, and password forms such as `db_password = "..."`
or an unquoted `PASSWORD=...`. Read both files before staging them.
`tests/test_scenarios.py` also fails when any committed result file matches
a secret pattern; it cannot catch the formats listed above.
Results written by anything other than `run.py` are redacted only if that
writer calls `run.redact_secrets`. The scratch Codex driver's 2026-10-17
files (`*-skill-codex-bench1.*`) are not redacted at all. Its 2026-10-18
files (`*-skill-codex-compact1.*`, `*-skill-codex-compact2.*`) pass the final
response through `run.redact_secrets`, with the same patterns and gaps. They
hold no tool-call evidence, so the manual read is still required.

Rescoring replays saved evidence with no model call:
`run.py --rescore <evidence.json> <scenario.md> --grader v2 [--mark TEXT]`
writes `<original-stem>-rescore-v2.md` beside the original, linking it; the
original is never edited. It reads runner evidence and the Sol trial
format. A check is PASS or FAIL only when the evidence proves it, otherwise
UNSCORED: file checks need `artifacts` and `changed_files` (an unchanged
file keeps its content from the rebuilt fixture), and `files_untouched`
passes only with a `changed_files` list. Hand-scored criteria are scored
separately.

Runner internals are regression-tested in `tests/test_scenarios.py` (no API
calls); run `python3 -m unittest discover tests`.
