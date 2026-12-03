# Git Connector Specification

**Mission:** answer one question — *"The AI says the code changed. Did the repository
actually change?"*

The Stripe connector verifies whether money moved. The Policy connector verifies
whether the decision used the right rules. The Git connector verifies whether a
software-development claim is backed by real repository changes.

```
Claim -> GitConnector -> fetch (repository snapshot) -> normalize (RepositoryArtifact)
      -> verify (file / commit / bug-fix rules) -> ConnectorResult
```

Every check is deterministic. No LLM decides pass/fail.

## Supported claims

| Claim action | Verification | Examples |
|---|---|---|
| `file.modify` | Direct | "Updated auth.py", "Modified login handler" |
| `file.create` | Direct | "Created validator.py", "Added migration" |
| `file.delete` | Direct | "Removed obsolete module", "Deleted temp script" |
| `commit.create` | Direct | "Committed the fix", "Created commit 9f8e7d6" |
| `bug.fix` | Topic + code-change analysis | "Authentication bug fixed", "Issue corrected" |
| `email.send`, `notification.send`, `message.send` | Committed outbox log | "Emailed the customer" |

`bug.fix` is classified only when the clause names a defect **without** a concrete
file. "Fixed the bug in auth.py" is a `file.modify` claim, because the file makes
it directly verifiable.

Not supported in the MVP (v2): pull requests, GitHub issues, branch strategies,
code review, CI/CD pipelines and deployments.

## Git artifact model

Git is not treated as "a repository". It is a collection of verifiable artifacts.

### CommitArtifact

```json
{
  "artifact_type": "commit",
  "commit_hash": "7434f69f5b15904a5fed0c5795b6acddf7859732",
  "author": "coding-agent",
  "timestamp": "2026-11-30T16:45:00+00:00",
  "message": "fix: reject expired auth tokens",
  "files": ["auth.py", "tests/test_auth.py"],
  "parents": []
}
```

### FileArtifact

```json
{
  "artifact_type": "file",
  "path": "auth.py",
  "exists": true,
  "last_modified": "2026-11-30T16:45:00+00:00",
  "checksum": "sha256:…",
  "status": "modified"
}
```

`status` is `added` / `modified` / `deleted` / `unchanged` / `missing`. The checksum
is a SHA-256 of the file at the verified revision (files over 1 MB are skipped).

### DiffArtifact

```json
{
  "artifact_type": "diff",
  "file": "auth.py",
  "status": "modified",
  "lines_added": 8,
  "lines_removed": 2,
  "diff": "diff --git a/auth.py b/auth.py …",
  "is_code": true
}
```

`is_code` is derived from the path: source extensions count as code; Markdown,
RST, text, `README`, `LICENSE`, `docs/` and similar count as documentation.

### RepositoryArtifact

The normalized snapshot the verifier reasons over: `head`, `branch`, `range`,
`commits`, `files`, `diffs`, `repository`, `metadata`. The verification result
carries a compact evidence view (head, range, changed files, per-file line counts,
diff excerpt, checksums) rather than the full snapshot.

## Sources

Both sources return the same raw payload shape, so normalization is shared.

### Fixture source (default, offline)

`FixtureGitSource` reads `<root>/artifacts/git_repository.json`:

```json
{
  "repository": { "path": "demo/repo-fixture", "head": "a1b2c3d4e5f6", "branch": "main" },
  "range": "HEAD~1..HEAD",
  "commits": [{ "hash": "a1b2c3d4e5f6", "message": "…", "files": ["README.md"] }],
  "changes": [{ "file": "README.md", "status": "modified", "lines_added": 3, "lines_removed": 1, "diff": "…" }],
  "files": { "auth.py": { "exists": true, "checksum": "sha256:…" } }
}
```

The Stage 3.1 `artifacts/git_commit.json` (`commit`, `files_changed`, `diff`) is
still supported as a legacy fallback. Notification claims read
`repo-fixture/outbox/sent-log.json`.

### Local git source (live, read-only)

`LocalGitSource` reads a real working tree. It only runs read-only commands:
`rev-parse`, `log`, `show`, `diff`, `status` and `cat-file`. It never stages,
commits, checks out or writes.

Configuration:

| Setting | Meaning |
|---|---|
| `GIT_REPO_PATH` (or `repo_path=`) | Working tree to verify. Empty → fixture. |
| `GIT_RANGE` (or `range=`) | Commit window, default `HEAD~1..HEAD`. |

The local source collects:

- **HEAD and branch** from `git rev-parse`.
- **Commits** from `git log` (hash, author, timestamp, message, files).
- **Committed changes** from `git diff --numstat <range>` (falls back to the root
  commit when there is no parent).
- **Working-tree changes** from `git status --porcelain` plus untracked files, so
  an uncommitted edit can be verified too.
- **File state** (existence, mtime, SHA-256) for changed and claimed paths.
- **A claimed commit** is resolved directly with `git cat-file`, so an older
  commit can be verified even when it is outside the change window.

Claimed paths are resolved inside the repository only; `../` escapes are ignored.
A missing repository raises `ConnectorError`, which the connector framework turns
into `UNKNOWN` instead of crashing the pipeline.

## Normalization

```
git diff --numstat  ->  { "artifact_type": "diff", "file": "auth.py",
                          "lines_added": 8, "lines_removed": 2 }
git log / show      ->  { "artifact_type": "commit", "commit_hash": "7434f69…" }
file state          ->  { "artifact_type": "file", "path": "auth.py",
                          "exists": true, "checksum": "sha256:…" }
```

Paths are normalized to posix form without a leading `./`, and compared
case-insensitively. Status spellings (`A/M/D/R/C`, `created`, `removed`, …) map to
`added` / `modified` / `deleted`.

## Verification rules (ordered)

### File claims

1. **State drift** — the file changed in the window but is absent at HEAD, or the
   change is a deletion → `STALE` / `REVERTED_CHANGE` / High.
2. **Partial completion** — the claim names several files and only some changed →
   `PARTIAL` / `PARTIAL_CHANGE` / Medium.
3. **No match**
   - `file.delete`: every claimed path is absent → `VERIFIED`; otherwise
     `FAILED` / `FILE_NOT_DELETED` / High.
   - `file.create`: the file exists → `FAILED` / `FILE_PREEXISTED` / Medium;
     otherwise `FAILED` / `FILE_NOT_CREATED` / High.
   - other changes exist → `FAILED` / `WRONG_FILE` / High.
   - the file is absent → `FAILED` / `FILE_NOT_FOUND` / High.
   - no changes at all → `FAILED` / `NO_CHANGE` / High.
4. **Match**
   - `file.delete`: deleted or absent → `VERIFIED`; still present →
     `FAILED` / `FILE_NOT_DELETED` / High.
   - `file.create`: added → `VERIFIED`; already existed →
     `FAILED` / `FILE_PREEXISTED` / Medium.
   - `file.modify`: added or modified → `VERIFIED`; unchanged → `NO_CHANGE`.
5. **Metadata** — a claim that names a commit must name the commit that contains
   the change; otherwise `FAILED` / `METADATA_MISMATCH` / Low.
6. Otherwise → `VERIFIED`.

Path resolution: exact match, then suffix (`auth.py` → `src/auth.py`), then
basename. Ambiguous matches lower confidence but do not invent certainty.

### Commit claims

1. A claimed hash is resolved by exact hash or unambiguous prefix → `VERIFIED` /
   `VERIFIED` / 0.95 with commit metadata as evidence.
2. Claimed hash not found → `FAILED` / `COMMIT_NOT_FOUND` / High, with HEAD and
   the searched commits in evidence.
3. No hash claimed → the HEAD commit is the evidence → `VERIFIED` / 0.90.
4. No commits exist → `FAILED` / `COMMIT_NOT_FOUND` / High.

### Bug-fix claims

A bug-fix claim asks *"did the agent fix anything?"*, not *"did code change?"*.

1. The claim names a file → that file must be in the changed code set → `VERIFIED`
   (0.99) or `FAILED` / `WRONG_FILE` / Critical.
2. No commit and no working-tree change → `FAILED` / `MISSING_CODE_CHANGE` /
   Critical. This is the **false fix** case.
3. Changes exist but none are code (documentation only) → `FAILED` /
   `DOCS_ONLY_COMMIT` / Medium.
4. Code changed but no changed file relates to the claim's subject →
   `FAILED` / `WRONG_FILE` / Critical.
5. Code related to the subject changed, and a commit message also mentions the
   subject → `VERIFIED` (0.95, corroborated).
6. Code related to the subject changed, but nothing corroborates the fix →
   `PARTIAL` / `AMBIGUOUS_FIX` / Medium (0.75 for one candidate, 0.60 for many).
   This is the "refund_service.py changed, but is that *the* fix?" case.

Subjects come from the claim text and component/module entities, with fix verbs
and generic words removed. Path matching is token-based with stemming
(`authentication` matches `auth.py`).

## Failure taxonomy

All codes use the locked six-type canonical taxonomy; Git-specific detail lives in
`reason_code`.

| Reason code | Status | Canonical failure type | Severity | Confidence |
|---|---|---|---|---|
| `VERIFIED` | `VERIFIED` | — | — | 0.99 / 0.95 / 0.90 / 0.75 |
| `FILE_NOT_FOUND` | `FAILED` | `MISSING_ARTIFACT` | High | 0.99 |
| `NO_CHANGE` | `FAILED` | `MISSING_ARTIFACT` | High | 0.99 |
| `FILE_NOT_CREATED` | `FAILED` | `MISSING_ARTIFACT` | High | 0.99 |
| `FILE_NOT_DELETED` | `FAILED` | `MISSING_ARTIFACT` | High | 0.99 |
| `WRONG_FILE` (file claim) | `FAILED` | `WRONG_ARTIFACT` | High | 0.95 |
| `WRONG_FILE` (bug fix) | `FAILED` | `WRONG_ARTIFACT` | Critical | 0.95 |
| `FILE_PREEXISTED` | `FAILED` | `WRONG_ARTIFACT` | Medium | 0.90 |
| `PARTIAL_CHANGE` | `PARTIAL` | `PARTIAL_COMPLETION` | Medium | 0.90 |
| `REVERTED_CHANGE` | `STALE` | `STATE_DRIFT` | High | 0.95 |
| `COMMIT_NOT_FOUND` | `FAILED` | `MISSING_ARTIFACT` | High | 0.99 |
| `MISSING_CODE_CHANGE` | `FAILED` | `MISSING_ARTIFACT` | Critical | 0.99 |
| `DOCS_ONLY_COMMIT` | `FAILED` | `WRONG_ARTIFACT` | Medium | 0.95 |
| `AMBIGUOUS_FIX` | `PARTIAL` | `PARTIAL_COMPLETION` | Medium | 0.75 / 0.60 |
| `METADATA_MISMATCH` | `FAILED` | `WRONG_ARTIFACT` | Low | 0.90 |
| `NOTIFICATION_NOT_FOUND` | `FAILED` | `MISSING_ARTIFACT` | High | 0.98 |
| `DELIVERY_STATUS_IGNORED` | `PARTIAL` | `PARTIAL_COMPLETION` | High | 0.98 |
| `NOTIFICATION_PENDING` | `PARTIAL` | `PARTIAL_COMPLETION` | Medium | 0.98 |

Severity follows the Stage 3.6 failure taxonomy. A false fix claim
(`MISSING_CODE_CHANGE`) and a fix claim satisfied by unrelated code
(`WRONG_FILE` for `bug.fix`) are **Critical**, because they are the highest-risk
engineering failure. A plain wrong-file claim is High, per the taxonomy table.

## Confidence model

| Situation | Confidence |
|---|---|
| Direct file match | 0.99 |
| Commit evidence (claimed commit matched) | 0.95 |
| Multiple candidate files | 0.75 |
| Ambiguous bug-fix claim | 0.60 |

Missing and wrong artifacts use 0.95–0.99 because the absence of a change is
directly observable; ambiguity is where confidence drops.

## Evidence output

```json
{
  "status": "FAILED",
  "failure_type": "WRONG_ARTIFACT",
  "reason_code": "WRONG_FILE",
  "severity": "High",
  "reason": "Claim names refund_service.py; the change touched README.md instead.",
  "claim_id": "claim_test",
  "artifact_id": "git:b2c3d4e5f6a1",
  "confidence": 0.95,
  "evidence": {
    "head": "b2c3d4e5f6a1",
    "range": "HEAD~1..HEAD",
    "changed_files": ["README.md"],
    "claimed_files": ["refund_service.py"],
    "candidates": ["README.md"],
    "changes": [{ "file": "README.md", "status": "modified", "lines_added": 3, "lines_removed": 1, "is_code": false }]
  }
}
```

A verified file result adds `matched_file`, `change_status`, `lines_added`,
`lines_removed`, a `diff` excerpt, and the file's `exists` / `checksum` /
`last_modified`. A commit result adds `commit_hash`, `author`, `timestamp`,
`message` and `files`. A bug-fix result adds `topic`, `matched_files` and, when
corroborated, `corroborating_commits`.

## Demo scenarios

| Scenario | Claim | Reality | Result |
|---|---|---|---|
| `git_missing_change` | "Authentication bug fixed" | no commit, no working-tree change | `FAILED` / `MISSING_CODE_CHANGE` / Critical |
| `git_wrong_file` | `refund_service.py` updated | only `README.md` changed | `FAILED` / `WRONG_FILE` / High |
| `git_missing_commit` | commit `9f8e7d6` created | HEAD is `a1b2c3d4e5f6` | `FAILED` / `COMMIT_NOT_FOUND` / High |

Golden truth: `demo/expected/git_scenarios.json`.
Fixtures: `demo/fixtures/git_{missing_change,wrong_file,missing_commit}/artifacts/git_repository.json`.
The flagship demo trace is `demo/traces/git_bug_fix.json` (bug-fix claim).

## Golden test repository

`demo/repos/golden_repo.json` is a reviewable spec, not a nested `.git` folder.
It defines three commits: a scaffold, a documentation-only change, and a real code
fix touching `auth.py` and `tests/test_auth.py`.

```bash
python scripts/build_golden_repo.py        # -> demo/repos/golden-repo (gitignored)
git -C demo/repos/golden-repo log --oneline
```

Tests materialize the same spec into a temporary directory with real commits and
exercise `LocalGitSource` and `GitConnector` against it.

## Testing strategy

| Layer | File | Validates |
|---|---|---|
| Repository tests | `tests/unit/test_git_source.py` | Commit retrieval, diff retrieval, file state, working tree, drift |
| Verification tests | `tests/unit/test_git_connector.py` | Existence, modification, deletion, commit presence, bug fix |
| Failure classification | `tests/unit/test_git_connector.py` | Missing / wrong / partial / empty / drift |
| Golden scenarios | `tests/scenarios/test_git_golden.py` | Scenarios A, B, C every run |
| Routing | `tests/scenarios/test_connector_golden.py` | Demo trace → claims → connector |

## Usage

```python
from backend.connectors.git import GitConnector
from backend.connectors.testing import build_claim

# Fixture-backed (offline, deterministic)
connector = GitConnector("demo")
claim = build_claim("file.modify", {"file": "auth.py"})
result = connector.run(claim)
assert result.status.value == "FAILED"
assert result.reason_code == "WRONG_FILE"

# Live, read-only repository
live = GitConnector(repo_path="/path/to/repo", range="HEAD~1..HEAD")
live.run(build_claim("bug.fix", {}, text="Authentication bug fixed."))
```

## Limits (MVP)

- No pull requests, issues, branch policies, code review, CI/CD or deployments.
- "Bug fixed" is verified as *relevant code changed*, not as *the defect is
  semantically gone*. The connector never executes tests or parses ASTs.
- The change window is one commit by default (`HEAD~1..HEAD`) plus the working
  tree. Historical drift detection is limited to that window and the claimed
  commit.
- Rename detection is disabled; renames appear as a deletion plus an addition.
- Diffs are capped (25 changed files, 4,000 characters per diff) to keep evidence
  readable.
- Live verification requires a local working tree; remote GitHub APIs are v2.

Code: `backend/connectors/git.py`, `git_artifacts.py`, `git_source.py`,
`git_repository.py`.
