# Git Fixture

This directory is the read-only git fixture used by the Git connector (Stage 3.6).

- `outbox/sent-log.json` is the committed notification log used to verify
  "email sent" claims (demo Failure B).
- The fixture intentionally contains **no** `auth.py` change, so the agent's
  "fixed auth.py" claim is unsupported (demo Failure C).

Do not modify during a demo run.
