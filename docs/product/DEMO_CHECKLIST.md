# Demo Checklist (Stage 7.3)

Run this ten minutes before presenting. Every line has a command or a click.

## Automated gate

```bash
python scripts/validate_demo.py
python scripts/check_offline.py
python scripts/demo_check.py --live
```

`demo_check.py --live` prints PASS/FAIL for each item and exits non-zero on any
failure. A healthy run ends:

```
Demo environment OK: 19/19 checks, slowest screen 27ms.
```

## Static assets

| Check | How |
|---|---|
| Demo dataset frozen | `python scripts/validate_demo.py` |
| Demo script exactly 150s | `python scripts/validate_demo.py` |
| No external hosts | `python scripts/check_offline.py` |
| Backup screenshots | six files in `demo/screenshots/` |
| Backup video exactly 150s | `demo/video/manifest.json` + `demo_check.py` |
| PDF walkthrough | `demo/video/walkthrough.pdf` |
| Shortcuts | `/open/healthy`, `/open/policy-drift`, `/open/fixed` |
| Personas | `demo/personas/personas.json` |

## Live UI

| Check | Expected |
|---|---|
| Dashboard loads | under 1 second |
| Policy Drift visible | 386 Customers Affected, Critical |
| Failure Explorer loads | under 1 second |
| Evidence page loads | v3 → v4, `policy_v4.md` |
| Root Cause visible | "Refund service cache still references v3 while v4 is active" |
| Recommendation visible | `services/policy_loader.py` |
| Before/After visible | 386 → 16, 95.8%, 370 prevented |
| Demo path rehearsed | Dashboard → Explorer → Evidence → Fix → Before/After |

## Presentation setup

- [ ] Browser zoom at 100%, full screen, no bookmarks bar.
- [ ] Only one tab open: `http://localhost:3000/open/policy-drift`.
- [ ] Notifications silenced; no email or chat pop-ups.
- [ ] Backup video and PDF open in a second window (not the same screen).
- [ ] Phone timer ready for 150 seconds.
- [ ] Script open on a second device, not on the projected screen.
- [ ] Power cable connected; sleep disabled.
- [ ] WiFi can be off — the demo does not need it.

## The 150-second run

| Time | Action |
|---|---|
| 0–20s | Show the customer email. Let the pain land. |
| 20–45s | Dashboard. Point only at Policy Drift, 386, Critical. |
| 45–90s | Explorer → Evidence. v3 claimed, v4 active, 386 matching failures. |
| 90–120s | Fix Panel. Root cause, loader fix, suggested file, copy prompt. |
| 120–140s | Before/After. Say nothing for three seconds. 386 → 16, 95.8%. |
| 140–150s | Closing line, then stop. No extra explanation. |

## After the demo

- Ask: *Can a judge explain ProofLoop in one sentence?*
- Desired answer: *It finds AI mistakes before customers do, shows why they
  happened, and proves the fix worked.*
- If they can say that, the demo succeeded.
