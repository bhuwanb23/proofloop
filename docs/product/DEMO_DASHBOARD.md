# Demo Dashboard (Stage 6.1)

Landing screen:

- 🚨 Policy Drift
- 386 customers affected
- Critical severity
- 98% confidence
- Root cause: refund service still references policy v3
- Fix: update policy loader (`services/policy_loader.py`)
- Improvement: 386 → 16 (95.8%)
