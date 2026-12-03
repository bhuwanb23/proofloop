# Master Demo Narrative (Stage 7.1)

**Act 1 — Something is wrong.** Dashboard shows Policy Drift: 386 customers, Critical.

**Act 2 — ProofLoop proves it.** Evidence shows policy v3 used while policy v4 is active.

**Act 3 — ProofLoop explains it.** Root cause: refund-service loads policy_v3.md.

**Act 4 — ProofLoop recommends a fix.** Update the policy loader to resolve the active version dynamically.

**Act 5 — ProofLoop verifies improvement.** 386 → 16, 95.8% improvement, 370 customer failures prevented.

The two supporting stories: refund missing (87 → 2, 97.7%) and email mismatch (52 → 5, 90.4%).

This is the story, not the performance. The canonical 150-second timing, screen
order and closing line live in [DEMO_SCRIPT_SPEC.md](./DEMO_SCRIPT_SPEC.md) and
`demo/script/demo_script.json`.
