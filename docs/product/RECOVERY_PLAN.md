# Recovery Plan (Stage 7.3)

Even a perfect demo can fail. Four fallbacks exist, in order of preference.

## Backup 1 — Static screenshots

Folder: `demo/screenshots/`

| File | Screen |
|---|---|
| `01-customer-complaint.png` | Act 1 prop: the customer email |
| `02-dashboard.png` | Policy Drift, 386 customers, Critical |
| `03-failure-explorer.png` | Claim under investigation |
| `04-evidence-viewer.png` | v3 vs v4, evidence, diff |
| `05-fix-panel.png` | Root cause, fix, `services/policy_loader.py` |
| `06-before-after.png` | 386 → 16, 95.8%, 370 prevented |

Open them full-screen and narrate the same 150-second script. No browser needed.

## Backup 2 — Recorded video

Folder: `demo/video/`

`demo_backup.mp4` is exactly 150 seconds: six screens, 25 seconds each, in script
order at 1440×1000. Play it full-screen and stay quiet, or narrate live over it.
It is generated from the frozen screenshots, so it can never drift from the
locked numbers.

## Backup 3 — PDF walkthrough

`demo/video/walkthrough.pdf` contains the same six screens with captions. Useful
when a projector, browser or video codec misbehaves, or when a judge asks for a
take-away.

## Backup 4 — Frozen dataset

If the UI is unavailable, the story still exists as data and as the readable
script:

- `demo/script/demo_script.json` — canonical timings and narration
- `docs/product/DEMO_SCRIPT_SPEC.md` — teleprompter version
- `demo/baseline/demo_universe.json` — every locked number
- `demo/scenario_b_policy_drift/` — trace, policies, expected failures, root cause
- `demo/scenario_b_policy_drift/fixed_version/` — the verified after state

## If the laptop dies

Show the backup video or the PDF from a phone or a second machine. Every claim on
screen is one of the frozen numbers above, so the narration does not change.

## Regenerating the assets

With the stack running:

```bash
python scripts/capture_demo_assets.py
```

The script captures the six screens with headless Chrome, rebuilds the PDF and
encodes the 150-second video, then writes `demo/video/manifest.json` with the
measured duration. It fails loudly if the video is not 150 seconds.

## Presentation order under pressure

1. Live demo works → run the 150-second script.
2. One screen fails → refresh once; if it fails again, switch to screenshots.
3. Browser or laptop unstable → play the backup video.
4. No video → open the PDF and walk the six pages.
5. Nothing renders → read the script and quote the frozen numbers.

Never debug in front of judges.
