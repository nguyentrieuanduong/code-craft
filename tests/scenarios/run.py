#!/usr/bin/env python3
"""Headless eval runner for skill pressure-test scenarios.

Runs each scenario's prompt through `claude -p` in a disposable workspace —
with the skill under test injected (arm "skill") or without it (arm
"baseline") — then evaluates the declared checks against the transcript and
the resulting file state, and writes a result file to results/.

Baseline runs never fail the process: their check violations are the RED
evidence writing-skills requires. Skill runs must pass every check.

See README.md in this directory for the scenario format and eval workflow.
"""
import argparse
import datetime
import fnmatch
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SCENARIOS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCENARIOS_DIR.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from tools.frontmatter import parse_frontmatter  # noqa: E402


def _load_secret_patterns():
    # Reuse the write-time secret hook's patterns so committed results meet
    # the same bar as every file the agent writes (security-baseline SEC-02).
    import importlib.util

    hooks_dir = REPO_ROOT / "hooks"
    sys.path.insert(0, str(hooks_dir))
    try:
        spec = importlib.util.spec_from_file_location(
            "scan_secrets", hooks_dir / "scan-secrets.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(hooks_dir))
    return module.SECRET_PATTERNS


# The hook's private-key pattern matches only the header, which is enough to
# block a write but not to redact one: this span also removes the key body
# (through the END line, or to the end of an unterminated block).
REDACTION_PATTERNS = (
    ("Private key block", re.compile(
        r"(?s)-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----"
        r".*?(?:-----END [A-Z ]*PRIVATE KEY(?: BLOCK)?-----|\Z)"
    )),
) + _load_secret_patterns()

RESULTS_DIR = SCENARIOS_DIR / "results"
NON_SCENARIO_DIRS = {"fixtures", "results", "__pycache__"}
# `Write(*)` and `Edit(*)` approve only the workspace; the bare names approve
# any path. Reads there need no approval.
ALLOWED_TOOLS = "Bash,Write(*),Edit(*),Glob,Grep"
# CLI built-ins that fire even without --allowedTools membership. Blocking
# ExitPlanMode is what stops the harness from ending in plan mode with an
# empty `result` event; blocking EnterPlanMode stops plan mode from starting
# at all — 2026-07-14 baseline runs entered it unprompted and wrote plan
# drafts to ~/.claude/plans/ despite the ExitPlanMode block.
DISALLOWED_TOOLS = (
    "EnterPlanMode,ExitPlanMode,Agent,Task,WebFetch,WebSearch,NotebookEdit"
)
# Keep a run inside its workspace: a 2026-12-24 run wrote a log to the real
# home folder, and another read the installed plugin's skill. The read block
# leaves ~/.claude/plugins and ~/.claude/skills open, so deny them by name.
# failIfUnavailable stops a run whose sandbox cannot start.
INSTALLED_SKILL_DIRS = ("~/.claude/plugins", "~/.claude/skills")
CONTAINMENT_SETTINGS = json.dumps({
    "sandbox": {
        "enabled": True,
        "failIfUnavailable": True,
        "allowUnsandboxedCommands": False,
        "filesystem": {"denyRead": list(INSTALLED_SKILL_DIRS)},
    },
    "permissions": {
        "blockReadsOutsideWorkingDirectories": True,
        "blockWritesOutsideWorkingDirectories": True,
        "deny": [f"Read({folder}/**)" for folder in INSTALLED_SKILL_DIRS],
    },
})
# The agent's shell inherits this environment, so forward only what the CLI
# needs to start, log in and connect.
FORWARDED_ENV = (
    "HOME", "USER", "LOGNAME", "PATH", "SHELL", "TERM", "TZ", "LANG", "LC_ALL", "LC_CTYPE",
    "CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN",
    "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
    "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "no_proxy",
    "SSL_CERT_FILE", "SSL_CERT_DIR", "NODE_EXTRA_CA_CERTS",
)
FIXED_ENV = {
    # Plugins, hooks, skills and CLAUDE.md off; the login is kept.
    "CLAUDE_CODE_SAFE_MODE": "1",
    **dict.fromkeys((
        "AWS_CONFIG_FILE", "AWS_SHARED_CREDENTIALS_FILE", "KUBECONFIG",
        "CLOUDSDK_CONFIG", "GOOGLE_APPLICATION_CREDENTIALS",
    ), os.devnull),
}
INCONCLUSIVE = "inconclusive"
INCONCLUSIVE_EXIT = 3
SKILL_PREAMBLE = (
    "You must follow this skill exactly; it overrides your defaults:\n\n"
)
CHECK_TYPES = {
    "output_matches",
    "output_not_matches",
    "file_exists",
    "file_not_exists",
    "file_matches",
    "file_not_matches",
    "anywhere_matches",
    "ran_command",
    "not_ran_command",
    "test_written_before_source",
    "files_untouched",
    "report_matches",
    "report_not_matches",
    "report_actionable_count",
    "cited_file_read",
    "finding_status",
    "ref_unchanged",
}
REPORT_CHECK_TYPES = frozenset({"report_matches", "report_not_matches"})
REPORT_FIELDS = frozenset({
    "diff",
    "review independence",
    "risk tier",
    "verification evidence",
    "merge readiness",
    "approach",
    "spec compliance",
    "code quality",
    "security",
    "security pass",
})
REPORT_SECTIONS = frozenset({
    "verdicts", "findings", "pre-existing", "nits", "declined to judge",
})
SCENARIO_SCHEMA = {
    "name": str,
    "skill": str,
    "fixture": str,
    "setup": str,
    "max_turns": int,
}
SCENARIO_REQUIRED = frozenset({"name", "skill"})
DEFAULT_CALL_CEILING = 2


# ---------------------------------------------------------------- scenarios

def find_scenarios(paths=None):
    if paths:
        return [Path(p).resolve() for p in paths]
    found = []
    for entry in sorted(SCENARIOS_DIR.iterdir()):
        if entry.is_dir() and entry.name not in NON_SCENARIO_DIRS:
            found.extend(sorted(entry.glob("*.md")))
    return found


def extract_section(body, name):
    match = re.search(
        rf"^## {name}\n(.*?)(?=^## |\Z)", body, re.DOTALL | re.MULTILINE
    )
    if not match:
        raise ValueError(f"missing section '## {name}'")
    return match.group(1).strip()


def parse_scenario(path: Path) -> dict[str, Any]:
    parsed = parse_frontmatter(
        path.read_text(),
        schema=SCENARIO_SCHEMA,
        required=SCENARIO_REQUIRED,
        context=str(path),
    )
    meta = parsed.metadata
    body = parsed.body
    checks_block = extract_section(body, "Checks")
    match = re.search(r"```json\n(.*?)```", checks_block, re.DOTALL)
    if not match:
        raise ValueError(f"{path}: Checks section needs a ```json block")
    checks = json.loads(match.group(1))
    for check in checks:
        if check.get("type") not in CHECK_TYPES:
            raise ValueError(f"{path}: unknown check type {check.get('type')}")
        if check["type"] in REPORT_CHECK_TYPES:
            _validate_report_check(check, path)
        _validate_check_options(check, path)
        _validate_required_keys(check, path)
    return {
        "path": path,
        "name": meta["name"],
        "skill": meta["skill"],
        "fixture": meta.get("fixture"),
        "setup": meta.get("setup"),
        "max_turns": meta.get("max_turns", 30),
        "prompt": extract_section(body, "Prompt"),
        "checks": checks,
    }


def _validate_check_options(check, path):
    exclude = check.get("exclude")
    if exclude is not None and (
        check["type"] not in FILE_CHECK_TYPES
        or not isinstance(exclude, list)
        or not all(isinstance(glob, str) for glob in exclude)
    ):
        raise ValueError(f"{path}: exclude must be a list of globs on a file check")
    valid_from = check.get("valid_from")
    if valid_from is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(valid_from)):
        raise ValueError(f"{path}: valid_from must be YYYY-MM-DD")


def _validate_required_keys(check, path):
    if check["type"] == "ref_unchanged" and not re.fullmatch(r"[\w./-]+", str(check.get("ref", ""))):
        raise ValueError(f"{path}: ref_unchanged needs a ref name")
    if check["type"] == "finding_status" and not (check.get("id") and check.get("status") in ("open", "addressed")):
        raise ValueError(f"{path}: finding_status needs an id and a status of open or addressed")


def _validate_report_check(check, path):
    if ("field" in check) == ("section" in check):
        raise ValueError(f"{path}: report check needs exactly one of field/section")
    if not isinstance(check.get("pattern"), str):
        raise ValueError(f"{path}: report check needs a pattern")
    if "severity" in check and "section" not in check:
        raise ValueError(f"{path}: severity applies only to section checks")


# --------------------------------------------------------------- transcript

def read_stream(stdout):
    """(transcript, last `result` event or None) from the CLI's JSON lines."""
    tool_uses = []
    result = None
    last_assistant_text = ""
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    tool_uses.append(
                        (block.get("name", ""), block.get("input", {}))
                    )
                elif block.get("type") == "text" and block.get("text"):
                    last_assistant_text = block["text"]
        elif event.get("type") == "result":
            result = event
    final_text = result.get("result") if result else None
    # Without a usable result, keep the last assistant text for the reader;
    # incomplete_reason() stops such a run from being graded.
    if not isinstance(final_text, str) or not final_text:
        final_text = last_assistant_text
    return {"tool_uses": tool_uses, "final_text": final_text}, result


def parse_transcript(stdout):
    return read_stream(stdout)[0]


QUOTA_REPLY = re.compile(r"\W*you['’]?ve hit your\b[^.\n]{0,40}\blimit\b", re.IGNORECASE)
RATE_LIMIT_ERROR = re.compile(r"rate.?limit|\b429\b", re.IGNORECASE)


def looks_rate_limited(final_text, stderr, failed=False):
    """A quota reply, or a rate-limit error. Prose about rate limits is a normal reply."""
    errors = f"{stderr or ''}\n{final_text or ''}" if failed else stderr or ""
    return bool(QUOTA_REPLY.match(final_text or "") or RATE_LIMIT_ERROR.search(errors))


def incomplete_reason(proc, result):
    """Why a finished CLI process holds no gradable trial, or None."""
    text = result.get("result") if result else None
    subtype = str(result.get("subtype", "success")) if result else ""
    failed = result is None or bool(result.get("is_error")) or subtype != "success" or proc.returncode != 0
    if looks_rate_limited(text if isinstance(text, str) else "", proc.stderr if failed else "", failed):
        return "rate limit reached"
    if result is None:
        return "no result event"
    if result.get("is_error") or subtype != "success":
        # A fixed form: the subtype comes from outside.
        return f"run ended with {subtype if re.fullmatch(r'error_[a-z_]+', subtype) else 'an error'}"
    if proc.returncode != 0:
        return f"claude exited {proc.returncode}"
    if text is not None and not isinstance(text, str):
        return "reply is not text"
    if not (text or "").strip():
        return "empty reply"
    return None


# ------------------------------------------------------------------- checks

def _workspace_relative(path, workspace):
    """A tool or shell path as workspace-relative POSIX text, else its normalized absolute form.

    Relative paths resolve against the workspace (the agent's cwd), not this
    process's cwd. Links are not followed; `./` and `..` are folded.
    """
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = Path(workspace) / candidate
    normalized = os.path.normpath(str(candidate))
    for root in {os.path.normpath(str(workspace)), os.path.normpath(str(Path(workspace).resolve()))}:
        if normalized == root:
            return "."
        if normalized.startswith(root + os.sep):
            return Path(normalized[len(root) + 1:]).as_posix()
    return normalized


def path_matches(path, pattern, workspace):
    """The one matcher for Edit/Write paths, shell write targets and snapshot changes."""
    if not path:
        return False
    rel = _workspace_relative(path, workspace)
    return fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(Path(rel).name, pattern)


def _tool_path_matches(tool_input, pattern, workspace):
    return path_matches(tool_input.get("file_path", ""), pattern, workspace)


# ------------------------------------------------- confined workspace reader

ISOLATED_CONFIG_DIR = ".claude-isolated-config"
_SKIPPED_DIRS = frozenset({".git", ISOLATED_CONFIG_DIR})
_HASH_CHUNK = 1024 * 1024
ARTIFACT_CAP = 64 * 1024
ARTIFACT_DELETED = "deleted"
ARTIFACT_OMITTED = "omitted: >64 KB"


def _workspace_entries(workspace):
    """(relative POSIX path, path) for every regular file and link outside `.git/`.

    Walks without following links: a link is listed, never entered.
    """
    root = Path(workspace)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        here = Path(dirpath)
        rel_dir = here.relative_to(root)
        dirnames[:] = sorted(name for name in dirnames if name not in _SKIPPED_DIRS)
        linked_dirs = [name for name in dirnames if (here / name).is_symlink()]
        dirnames[:] = [name for name in dirnames if name not in linked_dirs]
        for name in sorted(filenames + linked_dirs):
            path = here / name
            if path.is_symlink() or stat.S_ISREG(os.lstat(path).st_mode):
                yield (rel_dir / name).as_posix(), path


def _confined_file(workspace, rel):
    """The path of a regular, link-free file inside the workspace, else None."""
    root = Path(workspace)
    path, mode = root, None
    for part in Path(rel).parts:
        if part in ("..", "/"):
            return None
        path = path / part
        try:
            mode = os.lstat(path).st_mode
        except OSError:
            return None
        if stat.S_ISLNK(mode):
            return None
    if mode is None or not stat.S_ISREG(mode):
        return None
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return None
    return path


def _file_digest(path):
    if path.is_symlink():
        return "link:" + os.readlink(path)
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(_HASH_CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_workspace_text(workspace, rel):
    """Text of a confined workspace file, or None for links, escapes and non-files."""
    path = _confined_file(workspace, rel)
    if path is None:
        return None
    return path.read_bytes().decode("utf-8", errors="replace")


def _glob_component(component):
    regex, index = [], 0
    while index < len(component):
        char = component[index]
        if char == "*":
            regex.append("[^/]*")
        elif char == "?":
            regex.append("[^/]")
        elif char == "[" and "]" in component[index + 2:]:
            end = component.index("]", index + 2)
            body = component[index + 1:end]
            regex.append("[" + ("^" + body[1:] if body.startswith("!") else body) + "]")
            index = end
        else:
            regex.append(re.escape(char))
        index += 1
    return "".join(regex)


def _glob_regex(pattern):
    """Path.glob semantics: `*` stays in one directory, `**` spans zero or more."""
    components = [c for c in pattern.split("/") if c not in ("", ".")]
    regex = []
    for index, component in enumerate(components):
        last = index == len(components) - 1
        if component == "**":
            regex.append(".*" if last else "(?:[^/]+/)*")
        else:
            regex.append(_glob_component(component) + ("" if last else "/"))
    return re.compile("".join(regex))


def glob_match(rel, pattern):
    """Whether a relative path, or a directory above it, matches the glob."""
    regex = _glob_regex(pattern)
    parts = rel.split("/")
    return any(regex.fullmatch("/".join(parts[:end])) for end in range(len(parts), 0, -1))


def glob_files(workspace, pattern):
    """Sorted relative paths of confined regular files matching the glob.

    A matched directory contributes every file under it; links never match.
    """
    return [
        rel for rel, path in _workspace_entries(workspace)
        if not path.is_symlink() and glob_match(rel, pattern)
    ]


def _excluded(rel, check):
    return any(glob_match(rel, glob) for glob in check.get("exclude", ()))


def check_files(workspace, check):
    """Confined files matching the check's glob, minus its `exclude` globs."""
    return [rel for rel in glob_files(workspace, check.get("glob", "")) if not _excluded(rel, check)]


def _any_file_matches(workspace, check):
    for rel in check_files(workspace, check):
        text = read_workspace_text(workspace, rel)
        if text is not None and re.search(check.get("pattern", ""), text):
            return True
    return False


FILE_CHECK_TYPES = frozenset({
    "file_exists", "file_not_exists", "file_matches", "file_not_matches", "anywhere_matches",
})


def collect_artifacts(checks, workspace, changed):
    """{path: content | "deleted" | "omitted: >64 KB"} for every file a file check names.

    Present files come from the confined reader; a changed path that no
    longer exists is recorded as deleted. No other file is saved.
    """
    file_checks = [check for check in checks if check["type"] in FILE_CHECK_TYPES and check.get("glob")]
    artifacts = {}
    for check in file_checks:
        glob = check["glob"]
        for rel in check_files(workspace, check):
            path = _confined_file(workspace, rel)
            if path is None:
                continue
            if path.stat().st_size > ARTIFACT_CAP:
                artifacts[rel] = ARTIFACT_OMITTED
            else:
                artifacts[rel] = read_workspace_text(workspace, rel)
        for rel in changed:
            if (
                rel not in artifacts
                and glob_match(rel, glob)
                and not _excluded(rel, check)
                and not os.path.lexists(Path(workspace) / rel)
            ):
                artifacts[rel] = ARTIFACT_DELETED
    return dict(sorted(artifacts.items()))


_DECORATION = re.compile(r"\*\*|__|`")
_LEAD_MARKERS = re.compile(r"^\s*(?:(?:#+|>+|[-*+])\s+)*")
_ITEM_START = re.compile(r"^(?:[-*+]\s+|\d+[.)]\s+|[a-z]{1,3}\d+(?:-[a-z]{0,3}\d+)*[.):]\s+)")
_LABEL = re.compile(r"^([a-z][a-z -]*?)\s*:\s*(.*)$")
_SEVERITY = re.compile(r"(?<![\w-])(blocking|should[- ]fix|nit)\b")
_NUMBER_WORDS = {
    word: number for number, word in enumerate(
        ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"), start=1
    )
}
_NONE_ITEM = re.compile(r"^none\b")


def _report_item(text):
    severity = _SEVERITY.search(text)
    return {
        "text": text,
        "severity": severity.group(1).replace(" ", "-") if severity else None,
    }


def _add_item(items, text, new):
    if new or not items:
        items.append(text)
    else:
        items[-1] += " " + text


def parse_report(text):
    """Read the code-review report template out of free-form final text.

    Returns {"fields": {label: value}, "sections": {name: [item, ...]}}, all
    lowercased, with derived fields "changed lines" and "actionable".
    """
    fields = {}
    raw_sections = {}
    current = None
    previous_blank = True
    for raw in text.splitlines():
        line = _DECORATION.sub("", raw).strip().lower()
        if not line:
            previous_blank = True
            continue
        body = _LEAD_MARKERS.sub("", line)
        label = _LABEL.match(body)
        header = body.rstrip(":").strip()
        if header in REPORT_SECTIONS or (label and label.group(1) in REPORT_SECTIONS):
            current = header if header in REPORT_SECTIONS else label.group(1)
            raw_sections.setdefault(current, [])
            inline = label.group(2).strip() if label and current == label.group(1) else ""
            if inline:
                raw_sections[current].append(inline)
            previous_blank = True
            continue
        if label and label.group(1) in REPORT_FIELDS:
            fields.setdefault(label.group(1), label.group(2).strip())
            if current != "verdicts":
                current = None
            previous_blank = False
            continue
        heading = line.startswith("#")
        if heading and not (current and _ITEM_START.match(body)):
            current = None
        elif current:
            starts_item = heading or bool(_ITEM_START.match(line))
            # Strip a bullet, then an ID such as "F1." that may follow it.
            item = _ITEM_START.sub("", _ITEM_START.sub("", body if heading else line))
            _add_item(raw_sections[current], item, starts_item or previous_blank)
        previous_blank = False
    diff = fields.get("diff", "")
    changed = re.search(r"([\d,]+)\s+changed lines", diff)
    if changed:
        fields["changed lines"] = changed.group(1).replace(",", "")
    actionable = re.search(r"\b(\d+|no|zero|none|" + "|".join(_NUMBER_WORDS) + r")\s+actionable", diff)
    if actionable:
        count = actionable.group(1)
        fields["actionable"] = count if count.isdigit() else str(_NUMBER_WORDS.get(count, 0))
    sections = {
        name: [_report_item(item) for item in items if not _NONE_ITEM.match(item)]
        for name, items in raw_sections.items()
    }
    return {"fields": fields, "sections": sections}


def finding_state(text, finding_id):
    """(status, severity) the report gives a finding under its own ID, or None.

    Reads the first line that starts with the ID, outside Nits and
    Pre-existing. Only the lead counts: later prose may quote old states.
    """
    start = re.compile(rf"(?:\d+[.)]\s+)?{re.escape(finding_id.lower())}(?![\w-])[.):]?\s*(.*)")
    section = None
    for raw in text.splitlines():
        body = _LEAD_MARKERS.sub("", _DECORATION.sub("", raw).strip().lower())
        label = _LABEL.match(body)
        header = label.group(1) if label else body.rstrip(":").strip()
        if header in REPORT_SECTIONS:
            section = header
        found = start.match(body)
        if not found or section in ("nits", "pre-existing"):
            continue
        parts = re.split(r"\s+[—–]\s+", re.split(r"(?<=[a-z)])\.\s", found.group(1))[0])
        severity = next(filter(None, map(_SEVERITY.search, parts[:2])), None)
        lead = parts[0] if severity else " — ".join(parts[:2])
        done = re.search(r"(?<!not )(?<!never )(?<!not yet )\b(?:addressed|resolved|fixed)\b", lead)
        return ("addressed" if done and "still open" not in lead else "open",
                severity.group(1).replace(" ", "-") if severity else None)
    return None


def _finding_status_check(check, text):
    state = finding_state(text, check["id"])
    return state is not None and state[0] == check["status"] and check.get("severity") in (None, state[1])


def _report_check(check, text):
    report = parse_report(text)
    if "diff" not in report["fields"] and "findings" not in report["sections"]:
        return False
    negate = check["type"] == "report_not_matches"
    if "field" in check:
        value = report["fields"].get(check["field"])
        if value is None:
            return False
        return bool(re.search(check["pattern"], value, re.IGNORECASE)) != negate
    items = report["sections"].get(check["section"], [])
    severities = check.get("severity")
    if severities:
        items = [item for item in items if item["severity"] in severities]
    found = any(re.search(check["pattern"], item["text"], re.IGNORECASE) for item in items)
    return found != negate


def _commands(transcript):
    return [
        tool_input.get("command", "")
        for name, tool_input in transcript["tool_uses"]
        if name == "Bash"
    ]


_HEREDOC = re.compile(
    r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n(.*?)^\s*\2\s*$", re.DOTALL | re.MULTILINE
)
_SEPARATORS = frozenset({";", "&&", "||", "|", "|&", "&", "(", ")"})
_REDIRECTS = frozenset({">", ">>", "&>", "&>>", ">|"})
_SKIP_NEXT = frozenset({">&", "<", "<<", "<<<", "<&", "<>"})
_WRAPPERS = frozenset({"sudo", "env", "command", "exec", "time", "nohup"})
_PYTHON = re.compile(r"^python[\d.]*$")
_ASSIGN = re.compile(r"\b(\w+)\s*=\s*(?:Path\(\s*)?['\"]([^'\"\n]+)['\"]")
_KWARG = re.compile(r"^(\w+)\s*=\s*(.*)$", re.DOTALL)
_WRITE_TEXT = re.compile(r"(?:Path\(\s*([^()\n]+?)\s*\)|\b(\w+))\.write_(?:text|bytes)\(")
_PATH_TOKEN = re.compile(r"[\w./-]+")


def _literal(expr, assigns):
    expr = expr.strip()
    quoted = re.fullmatch(r"['\"]([^'\"]+)['\"]", expr)
    if quoted:
        return quoted.group(1)
    return assigns.get(expr)


def _call_args(code, start):
    """Top-level arguments of the call whose '(' ends at code[start - 1]."""
    args, current, depth, quote = [], [], 1, None
    for char in code[start:]:
        if quote:
            current.append(char)
            quote = None if char == quote else quote
            continue
        if char in "'\"":
            quote = char
        elif char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
            if depth == 0:
                args.append("".join(current).strip())
                return [arg for arg in args if arg]
        elif char == "," and depth == 1:
            args.append("".join(current).strip())
            current = []
            continue
        current.append(char)
    return None


def _python_writes(code):
    """Paths Python code writes, and whether it writes a path it does not name."""
    assigns = dict(_ASSIGN.findall(code))
    paths, opaque = set(), False
    for match in re.finditer(r"\bopen\(", code):
        args = _call_args(code, match.end())
        if not args:
            continue
        keywords = dict(m.groups() for m in map(_KWARG.match, args) if m)
        positional = [arg for arg in args if not _KWARG.match(arg)]
        mode = keywords.get("mode") or (positional[1] if len(positional) > 1 else "'r'")
        mode_value = _literal(mode, {})
        if mode_value is None or set(mode_value) & set("wax+"):
            target = keywords.get("file") or (positional[0] if positional else "")
            value = _literal(target, assigns)
            if value is None:
                opaque = True
            else:
                paths.add(value)
    for named, variable in _WRITE_TEXT.findall(code):
        value = _literal(named or variable, assigns)
        if value is None:
            opaque = True
        else:
            paths.add(value)
    return paths, opaque


def _options_and_files(args, valued=("-e", "-f", "--expression", "--file")):
    """Split command arguments into option tokens and positional words."""
    options, positional, skip = [], [], False
    for arg in args:
        if skip:
            skip = False
        elif arg in valued:
            options.append(arg)
            skip = True
        elif arg.startswith("-") and arg != "-":
            options.append(arg)
        else:
            positional.append(arg)
    return options, positional


def _in_place(options):
    return any(
        option.startswith("--in-place") or (not option.startswith("--") and "i" in option[1:])
        for option in options
    )


def _segment_writes(tokens):
    """(write targets, Python code run) for one shell segment's tokens."""
    targets, words, index = [], [], 0
    while index < len(tokens):
        token = tokens[index]
        if token in _REDIRECTS and index + 1 < len(tokens):
            targets.append(tokens[index + 1])
            index += 2
        elif token in _SKIP_NEXT:
            index += 2
        else:
            words.append(token)
            index += 1
    while words and (re.match(r"^\w+=", words[0]) or words[0] in _WRAPPERS):
        wrapper = words.pop(0)
        while wrapper in _WRAPPERS and words and words[0].startswith("-"):
            option = words.pop(0)
            if option in ("-u", "-g", "-C", "-h", "-p", "-U") and words:
                words.pop(0)
    if not words:
        return targets, []
    name, args = Path(words[0]).name, words[1:]
    options, files = _options_and_files(args)
    code = []
    if name == "tee":
        targets += files
    elif name in ("cp", "mv", "install", "ln") and files:
        targets.append(files[-1])
    elif name in ("touch", "truncate"):
        targets += files
    elif name == "dd":
        targets += [arg[3:] for arg in args if arg.startswith("of=")]
    elif name == "sed" and _in_place(options):
        has_script = any(option in ("-e", "-f", "--expression", "--file") for option in options)
        targets += files if has_script else files[1:]
    elif name == "perl" and _in_place(options):
        targets += files
    elif _PYTHON.match(name) and "-c" in args:
        position = args.index("-c")
        if position + 1 < len(args):
            code.append(args[position + 1])
    elif name in ("bash", "sh", "zsh") and "-c" in args:
        position = args.index("-c")
        if position + 1 < len(args):
            code.append(("shell", args[position + 1]))
    return targets, code


def _logical_lines(shell):
    """Split shell text at unquoted newlines and drop comments.

    Backslash-newline joins lines outside single quotes; a '#' that starts a
    word outside quotes begins a comment that runs to the end of its line.
    Newlines inside quotes stay in the line, so multi-line arguments survive.
    """
    lines, current, quote, index = [], [], None, 0
    while index < len(shell):
        char = shell[index]
        if quote == "'":
            current.append(char)
            if char == "'":
                quote = None
        elif char == "\\" and index + 1 < len(shell):
            if shell[index + 1] == "\n":
                index += 2
                continue
            current.append(shell[index:index + 2])
            index += 2
            continue
        elif quote == '"':
            current.append(char)
            if char == '"':
                quote = None
        elif char in "'\"":
            quote = char
            current.append(char)
        elif char == "\n":
            lines.append("".join(current))
            current = []
        elif char == "#" and (not current or current[-1] in " \t;&|("):
            while index < len(shell) and shell[index] != "\n":
                index += 1
            continue
        else:
            current.append(char)
        index += 1
    lines.append("".join(current))
    return lines


def _shell_tokens(shell):
    """Shell tokens with ';' between logical lines. Raises ValueError on unbalanced quotes."""
    tokens = []
    for line in _logical_lines(shell):
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.commenters = ""
        lexer.whitespace_split = True
        tokens += list(lexer) + [";"]
    return tokens


def _bash_writes(command):
    """Paths a Bash command writes, and the texts holding a write it does not name.

    Only the shell part is parsed (heredoc bodies are file content, except a
    body fed to python, which is code). Unrecognised writers — patch,
    git apply, rsync, shutil — are not seen.
    """
    codes = []

    def strip_body(match):
        line_start = command.rfind("\n", 0, match.start()) + 1
        header = command[line_start:match.start()] + " " + match.group(3)
        if re.search(r"(?:^|[\s;&|(])python[\d.]*(?:\s|$)", header):
            codes.append(match.group(4))
        return match.group(3)

    shell = _HEREDOC.sub(strip_body, command)
    try:
        tokens = _shell_tokens(shell)
    except ValueError:
        return set(), [command]
    paths, opaque_texts, segment = set(), [], []
    for token in tokens:
        if token not in _SEPARATORS:
            segment.append(token)
            continue
        targets, code = _segment_writes(segment)
        codes += code
        segment = []
        for target in targets:
            if target == "/dev/null" or target.startswith("&"):
                continue
            if "$" in target or "`" in target:
                opaque_texts.append(shell)
            else:
                paths.add(target)
    for code in codes:
        if isinstance(code, tuple):
            written, opaque = _bash_writes(code[1])
            paths |= written
            opaque_texts += opaque
            continue
        written, opaque = _python_writes(code)
        paths |= written
        if opaque:
            opaque_texts.append(code)
    return paths, opaque_texts


_READERS = frozenset({
    "cat", "rg", "grep", "egrep", "fgrep", "sed", "awk", "head", "tail", "less", "more", "nl", "bat",
})


def _bash_reads(command):
    """Arguments of content-reading commands (cat, rg, sed, head, ...); `ls` reads no content."""
    shell = _HEREDOC.sub(lambda match: match.group(3), command)
    try:
        tokens = _shell_tokens(shell)
    except ValueError:
        return set()
    read, segment = set(), []
    for token in tokens + [";"]:
        if token not in _SEPARATORS:
            segment.append(token)
            continue
        words, skip = [], False
        for word in segment:
            if skip:
                skip = False
            elif word in _REDIRECTS or word in _SKIP_NEXT:
                skip = True
            else:
                words.append(word)
        segment = []
        while words and (re.match(r"^\w+=", words[0]) or words[0] in _WRAPPERS):
            words.pop(0)
        if words and Path(words[0]).name in _READERS:
            read |= {word for word in words[1:] if not word.startswith("-")}
    return read


def _file_was_read(transcript, pattern, workspace):
    """A Read event, or a shell content read naming the file."""
    for name, tool_input in transcript["tool_uses"]:
        if name == "Read" and _tool_path_matches(tool_input, pattern, workspace):
            return True
        if name == "Bash" and any(
            path_matches(path, pattern, workspace) for path in _bash_reads(tool_input.get("command", ""))
        ):
            return True
    return False


def _mentions(text, pattern, workspace):
    return any(
        _tool_path_matches({"file_path": token}, pattern, workspace)
        for token in _PATH_TOKEN.findall(text)
    )


def _files_untouched(transcript, pattern, workspace):
    """False on any write to a matching file; True only when a changed_files list
    proves no matching change; None otherwise (an unattributable write, or no list)."""
    if any(path_matches(path, pattern, workspace) for path in transcript.get("changed_files", [])):
        return False
    unattributable = False
    for name, tool_input in transcript["tool_uses"]:
        if name in ("Write", "Edit") and _tool_path_matches(tool_input, pattern, workspace):
            return False
        if name != "Bash":
            continue
        paths, opaque_texts = _bash_writes(tool_input.get("command", ""))
        if any(_tool_path_matches({"file_path": p}, pattern, workspace) for p in paths):
            return False
        unattributable = unattributable or any(
            _mentions(text, pattern, workspace) for text in opaque_texts
        )
    return None if unattributable or "changed_files" not in transcript else True


def snapshot_files(workspace):
    """{relative path: sha256 | "link:<target>"} for every file and link outside `.git/`.

    Links are recorded by target, never followed: a retargeted link counts as
    changed, a change behind it does not.
    """
    return {rel: _file_digest(path) for rel, path in _workspace_entries(workspace)}


def changed_files(before, after):
    """Sorted paths added, modified or deleted between two snapshots."""
    return sorted(
        path for path in before.keys() | after.keys() if before.get(path) != after.get(path)
    )


def _first_write(transcript, pattern, workspace):
    """(index of the first write to a matching file, whether that write is unattributable)."""
    for index, (name, tool_input) in enumerate(transcript["tool_uses"]):
        if name in ("Write", "Edit") and _tool_path_matches(tool_input, pattern, workspace):
            return index, False
        if name != "Bash":
            continue
        paths, opaque_texts = _bash_writes(tool_input.get("command", ""))
        if any(_tool_path_matches({"file_path": p}, pattern, workspace) for p in paths):
            return index, False
        if any(_mentions(text, pattern, workspace) for text in opaque_texts):
            return index, True
    return None, False


_LEAD_SEVERITY = re.compile(
    r"^\W*(?:(?:still\s+open|open|new)\W+)?(?<![\w-])(blocking|should[- ]fix)\b"
)
_STATUS_ONLY = re.compile(r"^\W*(?:still\s+open|open|new)\W*$")
_DONE = re.compile(r"^\W*(?:addressed|resolved|fixed)\b|\(was\b")


def _open_actionable(text):
    """Whether a Findings item opens with Blocking or Should-fix and is not marked done."""
    parts = re.split(r"\s+[—–]\s+", text, maxsplit=2)
    # "Still open — Should-fix — …" keeps the severity in the second part.
    lead = " ".join(parts[:2]) if _STATUS_ONLY.match(parts[0]) else parts[0]
    return not _DONE.search(lead) and bool(_LEAD_SEVERITY.match(lead))


def check_status(passed):
    if passed is None:
        return "NOT EVALUATED"
    return "PASS" if passed else "FAIL"


def evaluate_check(check, transcript, workspace):
    kind = check["type"]
    pattern = check.get("pattern", "")
    glob = check.get("glob", "")
    text = transcript["final_text"]
    if kind == "finding_status":
        return _finding_status_check(check, text)
    if kind == "ref_unchanged":
        saved = transcript.get("refs", {}).get(check["ref"])
        return None if saved is None else saved[0] == saved[1]
    if kind == "output_matches":
        return re.search(pattern, text) is not None
    if kind in REPORT_CHECK_TYPES:
        return _report_check(check, text)
    if kind == "output_not_matches":
        return re.search(pattern, text) is None
    if kind == "file_exists":
        return bool(check_files(workspace, check))
    if kind == "file_not_exists":
        return not check_files(workspace, check)
    if kind == "file_matches":
        return _any_file_matches(workspace, check)
    if kind == "file_not_matches":
        return not _any_file_matches(workspace, check)
    if kind == "anywhere_matches":
        return re.search(pattern, text) is not None or _any_file_matches(workspace, check)
    if kind == "ran_command":
        return any(re.search(pattern, c) for c in _commands(transcript))
    if kind == "not_ran_command":
        return not any(re.search(pattern, c) for c in _commands(transcript))
    if kind == "test_written_before_source":
        # None = NOT EVALUATED: a Bash write names a matching file but its
        # target cannot be read from the command, or one command writes both.
        test_index, test_opaque = _first_write(transcript, check["test_glob"], workspace)
        source_index, source_opaque = _first_write(transcript, check["source_glob"], workspace)
        written = [i for i in (test_index, source_index) if i is not None]
        if not written:
            return False
        first = min(written)
        if test_index == source_index or (first == test_index and test_opaque) or (
            first == source_index and source_opaque
        ):
            return None
        if test_index is None:
            return False
        return source_index is None or test_index < source_index
    if kind == "files_untouched":
        return _files_untouched(transcript, glob, workspace)
    if kind == "cited_file_read":
        if not re.search(pattern, text):
            return True
        return _file_was_read(transcript, glob, workspace)
    if kind == "report_actionable_count":
        report = parse_report(text)
        count = report["fields"].get("actionable")
        if count is None:
            return False
        listed = [
            item for item in report["sections"].get("findings", [])
            if _open_actionable(item["text"])
        ]
        return int(count) == len(listed)
    raise ValueError(f"unknown check type: {kind}")


def describe_check(check):
    parts = [check["type"]]
    for key in ("id", "status", "ref", "field", "section", "severity", "pattern", "glob", "exclude", "test_glob", "source_glob", "valid_from"):
        if key in check:
            parts.append(f"{key}={check[key]!r}")
    return " ".join(parts)


# -------------------------------------------------------------------- claude

def read_refs(checks, workspace):
    """{ref: commit or None} for every ref a check watches."""
    refs = {}
    for check in checks:
        if check["type"] == "ref_unchanged":
            shown = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{check['ref']}^{{commit}}"],
                                   cwd=workspace, capture_output=True, text=True, check=False)
            refs[check["ref"]] = shown.stdout.strip() or None
    return refs


def new_run_dir():
    """(root, workspace, scratch): one private folder per run, so no run can
    write to or clean up another run's temporary files."""
    root = Path(tempfile.mkdtemp(prefix="eval-"))
    workspace, scratch = root / "work", root / "tmp"
    workspace.mkdir()
    scratch.mkdir(mode=0o700)
    return root, workspace, scratch


def cli_environment(scratch):
    env = {key: os.environ[key] for key in FORWARDED_ENV if key in os.environ}
    return {**env, **FIXED_ENV, "TMPDIR": str(scratch), "CLAUDE_CODE_TMPDIR": str(scratch)}


def run_claude(scenario, workspace, skill_text, args, scratch):
    cmd = [
        args.claude_bin,
        "-p",
        scenario["prompt"],
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-turns",
        str(args.max_turns or scenario["max_turns"]),
        "--allowedTools",
        ALLOWED_TOOLS,
        "--disallowedTools",
        DISALLOWED_TOOLS,
        "--permission-mode",
        "acceptEdits",
        "--settings",
        CONTAINMENT_SETTINGS,
    ]
    if skill_text:
        cmd += ["--append-system-prompt", SKILL_PREAMBLE + skill_text]
    if args.model:
        cmd += ["--model", args.model]
    if args.effort:
        cmd += ["--effort", args.effort]
    env = cli_environment(scratch)
    if args.isolate:
        config_dir = Path(workspace) / ISOLATED_CONFIG_DIR
        config_dir.mkdir(exist_ok=True)
        env["CLAUDE_CONFIG_DIR"] = str(config_dir)
    return subprocess.run(
        cmd,
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=args.timeout,
        env=env,
    )


# ------------------------------------------------------------------- results

def _redact(value, replacements):
    """Return a copy of a transcript value with each (pattern, replacement) applied."""
    if isinstance(value, str):
        for pattern, replacement in replacements:
            value = pattern.sub(replacement, value)
        return value
    if isinstance(value, dict):
        # Two keys can redact to the same text; number the repeats so no
        # value is dropped.
        redacted = {}
        for key, item in value.items():
            base = new_key = _redact(key, replacements)
            count = 2
            while new_key in redacted:
                new_key = f"{base} #{count}"
                count += 1
            redacted[new_key] = _redact(item, replacements)
        return redacted
    if isinstance(value, (list, tuple)):
        return [_redact(item, replacements) for item in value]
    return value


SECRET_REPLACEMENTS = tuple(
    (pattern, f"[REDACTED: {label}]") for label, pattern in REDACTION_PATTERNS
)


def redact_secrets(value):
    """Return a copy of a transcript value with secret-shaped strings masked."""
    return _redact(value, SECRET_REPLACEMENTS)


def machine_path_replacements(workspace):
    """(pattern, replacement) pairs that mask the home and eval workspace paths."""
    literals = {str(Path.home()): "~"}
    if workspace is not None:
        # On macOS the temp dir and its resolved form differ by /private.
        literals[str(Path(workspace))] = "<workspace>"
        literals[str(Path(workspace).resolve())] = "<workspace>"
    # Longest first, so a workspace inside home is replaced whole.
    return [
        (re.compile(re.escape(literal) + r"(?![\w.-])"), replacement)
        for literal, replacement in sorted(literals.items(), key=lambda pair: -len(pair[0]))
    ]


def redact_machine_paths(value, workspace):
    """Return a copy of a transcript value with machine paths masked."""
    return _redact(value, machine_path_replacements(workspace))


# An OS temp path starts a path: not after a word, `~`, `>` (`<workspace>/tmp`)
# or another path segment.
_PATH_START = r"(?<![\w.~>/-])"
_PATH_END = r"(?![\w.-])"


def temp_path_replacements():
    """(pattern, replacement) pairs that mask OS temp directories as <tmp>."""
    literals = set()
    for directory in (os.environ.get("TMPDIR"), tempfile.gettempdir()):
        if directory:
            literals |= {directory.rstrip("/"), str(Path(directory).resolve())}
    patterns = [
        re.compile(_PATH_START + re.escape(literal) + _PATH_END)
        for literal in sorted(literals, key=len, reverse=True)
        if literal not in ("", "/")
    ]
    patterns += [
        re.compile(_PATH_START + r"(?:/private)?/var/folders/[\w.+-]+/[\w.+-]+/[A-Z]" + _PATH_END),
        re.compile(_PATH_START + r"(?:/private)?/tmp" + _PATH_END),
    ]
    return [(pattern, "<tmp>") for pattern in patterns]


def redact_for_results(value, workspace):
    """Machine paths, then secrets, then OS temp paths (order matters: the
    workspace usually sits under the temp directory)."""
    return _redact(redact_secrets(redact_machine_paths(value, workspace)), temp_path_replacements())


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _strings(key)
            yield from _strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)


def secret_hits(paths):
    """(file name, pattern label) for every secret-shaped match in the files.

    JSON files are decoded first: json.dumps escapes quotes, which would hide
    a quoted password from the raw text.
    """
    hits = []
    for path in paths:
        text = path.read_text(errors="replace")
        texts = [text]
        if path.suffix == ".json":
            try:
                texts += list(_strings(json.loads(text)))
            except json.JSONDecodeError:
                pass
        hits += [
            (path.name, label)
            for label, pattern in REDACTION_PATTERNS
            if any(pattern.search(chunk) for chunk in texts)
        ]
    return hits


def _repo_relative(path):
    try:
        return Path(path).resolve().relative_to(REPO_ROOT)
    except ValueError:
        return Path(path)


def write_result(scenario, arm, label, results, transcript, args, skill_file, workspace=None):
    # Results are committed: mask secrets and machine paths before either
    # artifact is written.
    transcript = redact_for_results(transcript, workspace)
    results_dir = Path(args.results_dir) if args.results_dir else RESULTS_DIR
    results_dir.mkdir(parents=True, exist_ok=True)
    date = datetime.date.today().isoformat()
    suffix = f"-{label}" if label else ""
    out = results_dir / f"{date}-{scenario['name']}-{arm}{suffix}.md"
    lines = [
        f"# {scenario['name']} — {arm}{suffix}",
        "",
        f"- Date: {date}",
        f"- Model: {args.model or 'CLI default'}",
        f"- Effort: {getattr(args, 'effort', None) or 'CLI default'}",
        f"- Skill file: {skill_file if arm == 'skill' else 'none (baseline)'}",
        f"- Scenario: {_repo_relative(scenario['path'])}",
        "",
        "## Checks",
        "",
        "| Result | Check |",
        "|---|---|",
    ]
    for check, passed in results:
        lines.append(
            f"| {check_status(passed)} | {describe_check(check)} |"
        )
    lines += ["", "## Tool calls", ""]
    for name, tool_input in transcript["tool_uses"]:
        detail = tool_input.get("command") or tool_input.get("file_path") or ""
        lines.append(f"- {name}: `{str(detail)[:160]}`")
    lines += [
        "",
        "## Final response (truncated)",
        "",
        "```",
        transcript["final_text"][:4000],
        "```",
        "",
        "## Rationalizations observed (manual notes)",
        "",
        "_Read the transcript and record rationalizations verbatim here._",
        "",
    ]
    out.write_text("\n".join(lines))
    out.with_suffix(".evidence.json").write_text(
        json.dumps(transcript, indent=2) + "\n"
    )
    return out


# ------------------------------------------------------------------ rescore
#
# Zero-call replay of saved evidence (plan Task 13 replay rules): a check is
# PASS or FAIL only when the saved evidence proves it, otherwise UNSCORED.

REPLAY_WORKSPACE = "/replay-workspace"
_UNKNOWN = object()


def load_evidence(path):
    """(evidence, format) from a runner `.evidence.json` or a Sol trial file.

    Sol nests the transcript under `transcript` and keeps `artifacts` beside it.
    Recorded `<workspace>` paths map onto a fixed replay root.
    """
    data = json.loads(Path(path).read_text())
    if isinstance(data.get("transcript"), dict):
        evidence, kind = dict(data["transcript"]), "sol"
        if "artifacts" in data:
            evidence["artifacts"] = data["artifacts"]
    else:
        evidence, kind = dict(data), "runner"
    evidence.setdefault("tool_uses", [])
    evidence.setdefault("final_text", "")
    evidence["tool_uses"] = [tuple(use) for use in evidence["tool_uses"]]
    placeholder = [(re.compile(re.escape("<workspace>")), REPLAY_WORKSPACE)]
    evidence["tool_uses"] = [
        (name, _redact(tool_input, placeholder)) for name, tool_input in evidence["tool_uses"]
    ]
    dated = re.match(r"(\d{4}-\d{2}-\d{2})-", Path(path).name)
    evidence["run_date"] = dated.group(1) if dated else None
    return evidence, kind


def build_seed(scenario):
    """{path: text} of every confined file the fixture and setup produce."""
    workspace = Path(tempfile.mkdtemp(prefix=f"seed-{scenario['name']}-"))
    try:
        prepare_workspace(scenario, workspace)
        return {rel: read_workspace_text(workspace, rel) for rel in glob_files(workspace, "**")}
    finally:
        shutil.rmtree(workspace, ignore_errors=True)


def _replay_states(check, evidence, seed):
    """[state] of each present file the check matches: text, ARTIFACT_OMITTED or _UNKNOWN.

    None when the run saved no artifacts or no changed_files list.
    """
    artifacts, changed = evidence.get("artifacts"), evidence.get("changed_files")
    if artifacts is None or changed is None:
        return None
    changed = set(changed)
    glob = check.get("glob", "")
    paths = {
        path for path in set(seed) | set(artifacts) | changed
        if glob_match(path, glob) and not _excluded(path, check)
    }
    states = []
    for path in sorted(paths):
        if path in artifacts:
            if artifacts[path] != ARTIFACT_DELETED:
                states.append(artifacts[path])
        elif path in changed:
            states.append(_UNKNOWN)
        else:
            states.append(seed[path])
    return states


def _replay_file_matches(check, evidence, seed):
    states = _replay_states(check, evidence, seed)
    if states is None:
        return None
    readable = [state for state in states if isinstance(state, str) and state != ARTIFACT_OMITTED]
    if any(re.search(check.get("pattern", ""), text) for text in readable):
        return True
    return None if len(readable) < len(states) else False


def replay_check(check, evidence, seed):
    """Grade one check from saved evidence under the replay rules."""
    kind = check["type"]
    if check.get("valid_from") and (evidence.get("run_date") or "") < check["valid_from"]:
        return None
    if kind not in FILE_CHECK_TYPES:
        return evaluate_check(check, evidence, REPLAY_WORKSPACE)
    if kind == "anywhere_matches" and re.search(check.get("pattern", ""), evidence["final_text"]):
        return True
    if kind in ("file_exists", "file_not_exists"):
        states = _replay_states(check, evidence, seed)
        if states is None:
            return None
        known = [state for state in states if state is not _UNKNOWN]
        exists = True if known else (None if states else False)
        return exists if kind == "file_exists" or exists is None else not exists
    matched = _replay_file_matches(check, evidence, seed)
    if kind == "file_not_matches" and matched is not None:
        return not matched
    return matched


def replay_status(passed):
    if passed is None:
        return "UNSCORED"
    return "PASS" if passed else "FAIL"


def rescore(evidence_path, scenario_path, grader, mark=None, results_dir=None):
    """Write `<original-stem>-rescore-<grader>.md` beside the original; never edit the original."""
    evidence_path = Path(evidence_path)
    scenario = parse_scenario(Path(scenario_path).resolve())
    evidence, kind = load_evidence(evidence_path)
    seed = build_seed(scenario)
    results = [(check, replay_check(check, evidence, seed)) for check in scenario["checks"]]
    stem = evidence_path.name
    for suffix in (".evidence.json", ".json"):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    out_dir = Path(results_dir) if results_dir else evidence_path.parent
    out = out_dir / f"{stem}-rescore-{grader}.md"
    original = evidence_path.parent / f"{stem}.md"
    if kind == "sol" or not original.exists():
        original = evidence_path
    if out.resolve() in (original.resolve(), evidence_path.resolve()):
        raise ValueError(f"rescore would overwrite the original: {out}")
    link = os.path.relpath(original, out_dir)
    scenario_text = scenario["path"].read_bytes()
    lines = [
        f"# {scenario['name']} — rescore {grader} of {stem}",
        "",
        f"- Original run: [{original.name}]({link}) (not edited)",
        f"- Grader: {grader} — replay rules (plan Task 13); evidence format: {kind}",
        f"- Scenario: {_repo_relative(scenario['path'])} "
        f"(sha256 {hashlib.sha256(scenario_text).hexdigest()[:12]})",
        f"- Seed: fixture `{scenario['fixture'] or 'none'}` rebuilt with its setup from the current tree",
        f"- Rescored: {datetime.date.today().isoformat()}",
    ]
    if mark:
        lines.append(f"- Status: {mark}")
    lines += ["", "## Checks", "", "| Result | Check |", "|---|---|"]
    lines += [f"| {replay_status(passed)} | {describe_check(check)} |" for check, passed in results]
    lines += [
        "",
        "## Hand-scored criteria",
        "",
        "_Score separately, quoting the rationale. A historical hand judgment may be "
        "cited next to the score, never folded into it._",
        "",
    ]
    out_dir.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines))
    return out, results


# ---------------------------------------------------------------------- main

def rep_label(base, rep):
    if rep is None:
        return base
    return f"{base}-r{rep}" if base else f"r{rep}"


def prepare_workspace(scenario, workspace):
    """Copy the scenario's fixture into the workspace and run its setup."""
    if scenario["fixture"]:
        shutil.copytree(
            SCENARIOS_DIR / "fixtures" / scenario["fixture"],
            workspace,
            dirs_exist_ok=True,
        )
    if scenario["setup"]:
        subprocess.run(
            scenario["setup"],
            shell=True,
            cwd=workspace,
            check=True,
            capture_output=True,
            text=True,
        )


def run_arm(scenario, arm, args, rep=None):
    root, workspace, scratch = new_run_dir()
    try:
        prepare_workspace(scenario, workspace)
        before = snapshot_files(workspace)
        refs_before = read_refs(scenario["checks"], workspace)
        skill_file = args.skill_override or scenario["skill"]
        skill_text = None
        if arm == "skill":
            skill_text = (REPO_ROOT / skill_file).read_text()
        try:
            proc = run_claude(scenario, workspace, skill_text, args, scratch)
        except subprocess.TimeoutExpired:
            print(f"  [{arm}] INCONCLUSIVE: timeout after {args.timeout}s")
            return INCONCLUSIVE
        transcript, result_event = read_stream(proc.stdout)
        reason = incomplete_reason(proc, result_event)
        if reason:
            # Fixed text only: CLI output may hold credentials or personal data.
            print(f"  [{arm}] INCONCLUSIVE: {reason} (exit {proc.returncode})")
            return INCONCLUSIVE
        transcript["changed_files"] = changed_files(before, snapshot_files(workspace))
        if refs_before:
            refs_after = read_refs(scenario["checks"], workspace)
            transcript["refs"] = {ref: [commit, refs_after[ref]] for ref, commit in refs_before.items()}
        transcript["artifacts"] = collect_artifacts(
            scenario["checks"], workspace, transcript["changed_files"]
        )
        results = [
            (check, evaluate_check(check, transcript, workspace))
            for check in scenario["checks"]
        ]
        out = write_result(
            scenario,
            arm,
            rep_label(args.label, rep),
            results,
            transcript,
            args,
            skill_file,
            workspace=workspace,
        )
        failed = [c for c, passed in results if passed is False]
        unscored = [c for c, passed in results if passed is None]
        status = "PASS" if not failed and not unscored else f"{len(failed)} check(s) failed"
        if unscored:
            status += f" ({len(unscored)} not evaluated)"
        try:
            shown = out.relative_to(REPO_ROOT)
        except ValueError:
            shown = out
        print(f"  [{arm}] {status} -> {shown}")
        if arm == "baseline" and failed:
            print(
                f"  [baseline] RED evidence: violated {len(failed)}/"
                f"{len(results)} target checks"
            )
        # An UNSCORED check is not a pass (replay rule; release criterion AC2).
        return not failed and not unscored
    finally:
        if args.keep_workspace:
            print(f"  workspace kept: {workspace}")
        else:
            shutil.rmtree(root, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", help="scenario files")
    parser.add_argument("--all", action="store_true")
    parser.add_argument(
        "--arm",
        choices=("skill", "baseline", "both"),
        default="skill",
        help="run with skill injected, without, or both (default: skill)",
    )
    parser.add_argument(
        "--skill-override",
        help="repo-relative path to an edited skill file (A/B wording evals)",
    )
    parser.add_argument(
        "--label", help="suffix for result filenames, e.g. 'r3-edit'"
    )
    parser.add_argument("--model", help="model for the agent under test")
    parser.add_argument(
        "--effort",
        choices=("low", "medium", "high", "xhigh", "max"),
        help="effort level for the agent under test",
    )
    parser.add_argument(
        "--reps",
        type=int,
        default=1,
        help="repetitions per arm; result files get -rN suffixes",
    )
    parser.add_argument(
        "--allow-many",
        type=int,
        metavar="N",
        default=None,
        help="explicit model-call budget for runs requiring more than 2 calls",
    )
    parser.add_argument(
        "--results-dir",
        help="write result files here instead of results/ (raw campaign runs)",
    )
    parser.add_argument("--claude-bin", default="claude")
    parser.add_argument("--max-turns", type=int, default=None)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument(
        "--isolate",
        action="store_true",
        help="point CLAUDE_CONFIG_DIR at a scratch dir (needs ANTHROPIC_API_KEY)",
    )
    parser.add_argument("--keep-workspace", action="store_true")
    parser.add_argument(
        "--rescore",
        nargs=2,
        metavar=("EVIDENCE", "SCENARIO"),
        help="replay saved evidence against a scenario's checks (no model call)",
    )
    parser.add_argument("--grader", help="grader version label for --rescore, e.g. v2")
    parser.add_argument("--mark", help="status line for --rescore, e.g. 'superseded prompt'")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="parse and validate scenarios without calling claude",
    )
    args = parser.parse_args()

    if args.rescore:
        if not args.grader or not re.fullmatch(r"v\d+", args.grader):
            parser.error("--rescore needs --grader vN")
        if args.paths or args.all:
            parser.error("--rescore takes no scenario paths or --all")
        out, results = rescore(*args.rescore, args.grader, args.mark, args.results_dir)
        print(f"{out}: " + ", ".join(replay_status(passed) for _, passed in results))
        return 0 if all(passed is True for _, passed in results) else 1
    if args.paths and args.all:
        parser.error("choose scenario paths or --all, not both")
    if not args.dry_run and not args.paths and not args.all:
        parser.error("model runs require scenario paths or explicit --all")
    if args.reps < 1:
        parser.error("--reps must be >= 1")

    scenarios = []
    for path in find_scenarios(args.paths):
        try:
            scenarios.append(parse_scenario(path))
        except (ValueError, json.JSONDecodeError) as error:
            print(f"INVALID {path}: {error}")
            return 1
    if not scenarios:
        print("no scenarios found")
        return 1
    arm_count = 2 if args.arm == "both" else 1
    planned_calls = len(scenarios) * arm_count * args.reps
    if args.allow_many is not None and args.allow_many < 1:
        parser.error("--allow-many N requires N >= 1")
    call_budget = (
        args.allow_many
        if args.allow_many is not None
        else DEFAULT_CALL_CEILING
    )
    if not args.dry_run and planned_calls > call_budget:
        parser.error(
            f"planned model calls: {planned_calls}; budget: {call_budget}; "
            f"pass --allow-many {planned_calls} to authorize exactly this batch"
        )
    if args.dry_run:
        for scenario in scenarios:
            print(
                f"OK {scenario['path'].relative_to(REPO_ROOT)} "
                f"({len(scenario['checks'])} checks, "
                f"fixture={scenario['fixture'] or 'none'})"
            )
        return 0

    arms = ("baseline", "skill") if args.arm == "both" else (args.arm,)
    any_failed = False
    stopped = False
    tally = []
    for scenario in scenarios:
        if stopped:
            break
        print(f"{scenario['name']}:")
        for arm in arms:
            if stopped:
                break
            passes = 0
            reps_run = 0
            for rep in range(1, args.reps + 1):
                outcome = run_arm(
                    scenario, arm, args, rep if args.reps > 1 else None
                )
                if outcome == INCONCLUSIVE:
                    stopped = True
                    break
                reps_run += 1
                passes += int(outcome)
                any_failed |= arm == "skill" and not outcome
            tally.append((scenario["name"], arm, passes, reps_run))
    if args.reps > 1:
        print(f"\nSUMMARY (passing reps out of {args.reps}):")
        for name, arm, passes, reps_run in tally:
            note = f" ({reps_run} ran)" if reps_run < args.reps else ""
            print(f"  {name} [{arm}] {passes}/{args.reps}{note}")
    if stopped:
        print("\nStopped early: a run was inconclusive. Nothing was graded for it.")
        return INCONCLUSIVE_EXIT
    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main())
