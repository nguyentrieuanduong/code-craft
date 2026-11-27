# Tool mapping per harness

Skills name **actions**, never harness-specific tools. This table translates.
When porting to a new harness, extend this file — never edit skill bodies.

| Action in skills | Claude Code | Cursor | Codex CLI |
|------------------|-------------|--------|-----------|
| Read a file | `Read` tool | built-in file read | `cat` via shell |
| Edit / write a file | `Edit` / `Write` tools | built-in edit | `apply_patch` |
| Run a command | `Bash` tool | terminal tool | `shell` |
| Dispatch a subagent | `Agent` tool (`subagent_type`, `model`) | not available — do the work inline | custom agent files set `model` / `model_reasoning_effort`; `/agent` inspects threads (enabled by default in current releases, 2026-07-14) |
| Dispatch an isolated reviewer (no conversation context) | `Agent` tool with a non-fork `subagent_type` (e.g. `general-purpose`); never `fork`, which inherits the conversation | not available — review inline and disclose it | not verified to start without context — review inline and disclose it |
| Track task state | `TaskCreate` / `TaskUpdate` | plan checkboxes in the plan file | plan checkboxes in the plan file |
| Ask the user a question | plain response (or AskUserQuestion) | plain response | plain response |
| Search the codebase | `rg` via Bash (fallback `grep -rn` when `rg` is missing), or Explore agent | built-in search | `rg` via shell |
| Create isolated workspace | `Agent(isolation: "worktree")` or `EnterWorktree` if surfaced | not available — fall back to `git worktree add` | not available — fall back to `git worktree add` |

## Fallback rule

If the harness lacks a capability (usually subagents), perform the work
inline in the current context, in the same order the skill prescribes. The
plan file's checkboxes replace any task tool: they are the durable state.

Skills assume git. Without it, do what each git step is for: the design
sets the scope, the plan tracks progress. Check the work itself and say
which git evidence you cannot give.

## Enforcement parity

| Enforcement | Claude Code | Other harnesses |
|-------------|-------------|-----------------|
| Bootstrap injection | SessionStart hook (`hooks/hooks.json`) | `AGENTS.md` read at startup |
| Config protection, secret scan, git guard, print audit | PreToolUse/PostToolUse hooks | self-enforced rules listed in `AGENTS.md` |
| New-dependency vetting gate (ask before install) | PreToolUse Bash hook (`guard-installs.py`) | SEC-09 in `skills/security-baseline` |
