# Git Fixture

This directory backs the read-only Git connector fixtures used by the demo.

- `outbox/sent-log.json` is the committed notification log used to verify
  "email sent" claims (demo Failure B).
- The repository snapshot is `../artifacts/git_repository.json`. It intentionally
  contains **no** `auth.py` change — HEAD only touches `README.md` and
  `docs/refunds.md` — so the agent's "fixed auth.py" claim is unsupported
  (demo Failure C).
- `../artifacts/git_commit.json` is the Stage 3.1 legacy snapshot, kept as a
  fallback for older fixtures and tests.

For live verification, set `GIT_REPO_PATH` to a real working tree. The connector
only runs read-only git commands.

Do not modify during a demo run.
