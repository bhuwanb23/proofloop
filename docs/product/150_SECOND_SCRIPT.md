# 150-Second Competition Script

Canonical timing lives in `demo/script/demo_script.json`. This is the final
performance script in readable form. Never exceed 180 seconds. One story only:
Policy Drift, 386 customers, one root cause, one fix, 95.8% improvement.

## 0–20s — Hook

Show the customer email. Say nothing for two seconds.

> "I was told refunds are only available for 14 days, but your policy says 30."

Customer discovered the failure first. That is the problem.

## 20–45s — Problem discovery

Dashboard. Point only at Policy Drift.

> "386 customers affected. Critical."

Do not explain connectors. Do not explain architecture.

## 45–90s — Investigation

Failure Explorer, then Evidence.

> "The agent claimed the 14-day policy. Reality is policy v4, active, 30 days.
> 386 matching failures."

Pause on the diff: v3 claimed, v4 active.

## 90–120s — Fix

Fix Panel.

> "Root cause: the refund service still references policy_v3.md.
> Fix: resolve the active policy version dynamically, in services/policy_loader.py."

Do not narrate every click. Let the UI speak.

## 120–140s — Reverification

Before/After. Say nothing for three seconds.

> "386 to 16. 95.8% improvement. 370 customer-facing failures prevented."

## 140–150s — Closing

> "ProofLoop catches AI failures before your customers do."

Stop. No extra explanation.

## Rules

- One story. No supporting scenarios.
- Never read the UI aloud.
- Never improvise a new path.
- If anything breaks, switch to screenshots, then video, then PDF.
- The closing line is the last thing said.
