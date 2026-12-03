# Demo Validation Checklist (Stage 8.1)

Run this before every demo and before sign-off.

## Automated

```bash
python scripts/validate_demo.py
python scripts/check_offline.py
python scripts/demo_check.py --live
```

Expected: `validate_demo.py` passes, `check_offline.py` reports 0 external calls,
`demo_check.py --live` reports 19/19 and slowest screen under 1 second.

## Environment

- [ ] `docker compose up` reaches healthy state in under 30 seconds.
- [ ] Dashboard available at `http://localhost:3000`.
- [ ] API health at `http://localhost:8000/health` returns `ok`.
- [ ] `GET /api/v1/demo/status` returns `ready` with all three scenarios available.
- [ ] No external API keys configured.

## Demo flow

- [ ] `/open/policy-drift` redirects to the dashboard in drift mode.
- [ ] Dashboard shows Policy Drift, 386 Customers Affected, Critical.
- [ ] Failure Explorer loads and shows the claim, artifact, diff.
- [ ] Evidence page shows v3 → v4.
- [ ] Fix Panel shows root cause, `services/policy_loader.py`, patch preview.
- [ ] Before/After shows 386 → 16, 95.8%, 370 prevented.
- [ ] Every screen loads in under 1 second.

## Offline

- [ ] WiFi disabled; full flow still works.
- [ ] Restarted machine; demo works immediately.

## Repeatability

- [ ] Ran the full flow 3 times; identical output each time.
- [ ] Backup screenshots, video (150s), and PDF present and open.

## Human validation

- [ ] Showed demo to 1 engineer, 1 PM, 1 non-technical person.
- [ ] Each could state: "It finds AI failures before customers do, shows why they
      happened, and proves the fix worked."

## Sign-off

Go only if every box above is checked and no critical defect remains. See
`SIGN_OFF_REPORT.md`.
