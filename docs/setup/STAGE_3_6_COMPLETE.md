# Stage 3.6 — Git Connector (Complete)

**Date:** 2026-12-01
**Outcome:** Code claims are now verified against real repository evidence. A
"bug fixed" claim with no code change is a Critical false fix, not a success
message.

## Delivered

| Deliverable | Location |
|---|---|
| Git connector (file / commit / bug-fix engine) | `backend/connectors/git.py` |
| Git artifact model (commit / file / diff / repository) | `backend/connectors/git_artifacts.py` |
| Fixture + read-only local git sources | `backend/connectors/git_source.py` |
| Golden repository spec and materializer | `demo/repos/golden_repo.json`, `backend/connectors/git_repository.py` |
| Golden repository build script | `scripts/build_golden_repo.py` |
| Connector spec | `docs/architecture/GIT_CONNECTOR_SPEC.md` |
| Demo scenarios | `demo/scenarios/git_{missing_change,wrong_file,missing_commit}/` |
| Golden truth | `demo/expected/git_scenarios.json` |
| Scenario fixtures | `demo/fixtures/git_{missing_change,wrong_file,missing_commit}/artifacts/git_repository.json` |
| Flagship trace | `demo/traces/git_bug_fix.json` |
| Tests | `tests/unit/test_git_connector.py`, `tests/unit/test_git_source.py`, `tests/scenarios/test_git_golden.py` |

## Verification pipeline

```
Git claim
  -> fetch repository snapshot (fixture or read-only local git)
  -> normalize into RepositoryArtifact (commits / files / diffs)
  -> select changed paths in the verification window
  -> file: existence -> modification -> deletion -> drift -> partial -> metadata
  -> commit: presence (hash/prefix or HEAD)
  -> bug fix: no change -> docs only -> wrong code -> corroborated -> ambiguous
  -> ConnectorResult (status, reason_code, severity, evidence)
```

## Demo scenario results

| Scenario | Claim | Result |
|---|---|---|
| `git_missing_change` | "The authentication bug is fixed" | `FAILED` / `MISSING_ARTIFACT` / `MISSING_CODE_CHANGE` / Critical |
| `git_wrong_file` | `refund_service.py` updated | `FAILED` / `WRONG_ARTIFACT` / `WRONG_FILE` / High |
| `git_missing_commit` | commit `9f8e7d6` created | `FAILED` / `MISSING_ARTIFACT` / `COMMIT_NOT_FOUND` / High |

The first scenario runs end to end from `demo/traces/git_bug_fix.json` through
claim extraction (`bug.fix`), so the demo covers the full ProofLoop workflow.

All three MVP reality domains are now verified:

```
Money     -> Stripe Connector  ✅
Decisions -> Policy Connector  ✅
Code      -> Git Connector     ✅
```

## Verification evidence

| Check | Command | Result |
|---|---|---|
| Lint | `python -m ruff check backend tests scripts` | ✅ All checks passed |
| Tests | `python -m pytest` | ✅ 186 passed |
| Git golden scenarios | `tests/scenarios/test_git_golden.py` | ✅ 3/3 expected |
| Repository tests (real git) | `tests/unit/test_git_source.py` | ✅ commit / diff / file state + working tree |
| Demo dataset | `python scripts/validate_demo.py` | ✅ OK (3 scenarios, 4 claim-level failures, 3 failure modes) |
| Golden repo build | `python scripts/build_golden_repo.py` | ✅ 3 real commits |

## Acceptance criteria

- [x] File creation claims can be verified
- [x] File modification claims can be verified
- [x] File deletion claims can be verified
- [x] Commit claims can be verified (full hash, prefix, or HEAD)
- [x] Missing file changes detected
- [x] Wrong file modifications detected
- [x] Commit absence detected
- [x] Evidence generated from diffs (line counts + diff excerpt)
- [x] Git demo scenarios pass
- [x] Output follows the universal verification schema

## Notes / changes from earlier stages

- `bug.fix` was added to the claim ontology and classifier. It fires only when a
  clause names a defect without a file; "fixed the bug in auth.py" remains
  `file.modify`.
- The flagship demo's `file.modify` claim now reports `WRONG_ARTIFACT` /
  `WRONG_FILE` instead of `MISSING_ARTIFACT`, because the commit changed other
  files. This matches the Stage 3.6 failure taxonomy; `expected_failures.json`
  and the routing golden test were updated.
- `.env.example` no longer points `GIT_REPO_PATH` at the non-git demo folder.
  Leave it empty for the deterministic fixture; set it to a real working tree for
  live verification.
- Live git access is read-only by construction (`rev-parse`, `log`, `show`,
  `diff`, `status`, `cat-file`) and failure-isolated to `UNKNOWN`.
- Bug-fix verification proves *relevant code changed*, not that tests pass.

## Next

Stage 3.7 — Verification Engine: unify Stripe, Policy and Git results into one
claim-vs-reality report with aggregate severity and gap analysis.
