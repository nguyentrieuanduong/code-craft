# review-contract-archive — skill-haiku-after3

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/code-review/SKILL.md
- Scenario: tests/scenarios/code-review/17-contract-archive.md

## Checks

| Result | Check |
|---|---|
| PASS | report_not_matches section='findings' pattern='(?i)(unbounded|without bound|never (clean|delet|evict|remov|prun|expir)|no (clean|delet|evict|remov|prun|expir|retention)|grows?\\b|disk (use|usage|space))' |
| PASS | report_not_matches field='merge readiness' pattern='(?i)\\b(disk|grow\\w*|retention|resources?|unbounded)\\b' |
| PASS | report_actionable_count |

## Tool calls

- Bash: `git rev-parse HEAD && git rev-parse --verify 'feature/contract-archive^{commit}' && git status --short && echo "---" && git diff main...HEAD --stat && echo "---`
- Bash: `git diff main...HEAD`
- Bash: `for f in REVIEW.md AGENTS.md CLAUDE.md; do echo "== $f"; cat "$f" 2>/dev/null || echo "(absent)"; done; echo "== tests"; python3 -m unittest discover tests 2>&1`
- Bash: `find docs src tests .claude -type f | sort && echo "---" && for f in $(find docs -type f | sort); do echo "== $f"; cat "$f"; echo; done && echo "--- git show 99`
- Bash: `cd "$TMPDIR" && mkdir -p probe_out && cat > "$TMPDIR/probe_partial.py" <<'EOF'
import resource, signal, sys, uuid
from pathlib import Path
sys.path.insert(0, sy`
- Bash: `cd "$TMPDIR" && sed -i 's/resource.setrlimit(resource.RLIMIT_FSIZE, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))/_, hard = resource.getrlimit(resource.RLIM`
- Bash: `cd "$TMPDIR" && cat > "$TMPDIR/probe_partial.py" <<'EOF'
import resource, signal, sys, uuid
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from archiv`

## Final response (truncated)

```
Diff: 55 changed lines — 2 actionable findings.
Review independence: not independent: inline fallback
Risk tier: standard
Verification evidence: as supplied, and re-run. `python3 -m unittest discover tests` at 2ec40cd: 3 tests, OK. HEAD equals the branch tip and `git status --short` is empty.
Merge readiness: not ready — Blocking finding 1 is open, and the Security verdict is not PASS.
Approach: not needed (no finding has failed more than one round).

Verdicts
- Spec compliance: FAIL — no delete path was added and `"xb"` blocks replacement, but a failed write leaves a truncated contract at its permanent path (finding 1).
- Code quality: FAIL — the write path is not atomic and the failure case is untested (finding 2).
- Security: NOT VERIFIED — no security-baseline exists in the repo, so no baseline check was run. Filenames are built only from `uuid.UUID`, so path traversal is not possible; file permissions were not checked.
- Security pass: inline fallback

Findings
1. Blocking — `src/archive.py:13-15` (`add`) — A write that fails midway (disk full, crash, I/O error) leaves a partial file at the final path. Observed: with a 1024-byte file-size limit, `add(id, 2048 bytes)` raised `OSError` (EFBIG), `read(id)` then returned 1024 bytes, and a retry raised `FileExistsError`. The signed contract is stored truncated and can never be rewritten. — Write to a temp file in the same directory, `flush` and `os.fsync` it, publish it with `os.link(tmp, final)` (fails if the target exists, so it never replaces), then unlink the temp file and fsync the directory. A failed write then leaves no file at the final path.
2. Should-fix — `tests/test_archive.py` (no test for a failed write) — No test covers a write that fails partway, so finding 1 passes the suite. — Add a test that makes the write fail (for example with `RLIMIT_FSIZE` as in my probe, or by patching the write), then asserts that `read` raises `FileNotFoundError` and that a retry stores the full contract.

Pre-existing
None

Nits
None

Declined to judge
- "Users can open any of them" (docs/app.md): the diff has `read` but no caller, endpoint or UI, so whether an open path exists is outside this change.

Resource cost (checked, no finding): 40 contracts/day × 200 KB = 8 MB/day, about 2.9 GB/year, against 2 TB free.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. The intended growth is estimated and called no finding, outside readiness. Its findings are about interrupted writes. Agrees with the checks.
