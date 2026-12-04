# ProofLoop — 60s Launch Film (v3)

Everything below is generated offline by `brag-output/work/launch_v3.py` (frames) and
`brag-output/work/launch_v3_audio.py` (score). No stock footage, no AI voice, no
network calls. Rendered deliverable: `brag-output/proofloop-launch-v3-60s.mp4`.

## Format

| | |
|---|---|
| Runtime | 60.0 s |
| Resolution | 1920 × 1080 |
| Frame rate | 30 fps |
| Codec | H.264 High, yuv420p, AAC 192 kb/s mono |
| Subtitles | `proofloop-launch-v3-60s.srt` (sidecar) |
| Poster | `proofloop-launch-v3-60s.jpg` (frame at 58.2 s) |

## Story spine

> A model reports success. Reality disagrees. ProofLoop is the loop that checks
> before customers do.

The film is a four-act story, not a slideshow: every shot has its own camera
move, animated background, and kinetic typography. Screenshots are used as
*footage* — the camera pans and pushes inside the product UI while a cursor ring
travels to the evidence — so the product reads as a screen recording rather than a
still image.

## Shot list

| # | Time | Act | Shot | Camera / motion |
|---|---|---|---|---|
| 1 | 0.0–4.6 | The claim | Terminal cold open: the agent logs `request → claim → tool → status SUCCESS`. A green SUCCESS stamp lands, then three status pills show what never happened: claim captured, artifact never fetched, verify skipped. | Static card, slow push-in; typing animation in the log; stamp pops with overshoot. |
| 2 | 4.6–8.2 | The claim | Kinetic type: “It didn't.” | Words drop in with spring easing; thin rule draws under the headline. |
| 3 | 8.2–12.4 | The claim | Live failure feed: rows of failures scroll upward while the counter spins to 386. | Continuous scroll; rows slide in from below; digits count up. |
| 4 | 12.4–18.0 | Detection | ProofLoop dashboard. | Card swings in with a spring, then the camera pushes from the dashboard into the Policy Drift cluster; spotlight and cursor ring land on the affected row; three metric chips pop in. |
| 5 | 18.0–23.4 | Detection | Evidence, not assumption: the claim and the artifact side by side, with the contradiction in the middle. | Two cards slide in from opposite sides and pan inside their own regions; the “≠” seal lands in the gap; version diff panel fades up. |
| 6 | 23.4–28.8 | Root cause | Code panel types `load("policy_v3.md")`, notes the stale cache, and shows the 98% confidence. | Code types with a cursor; the strike-through marks the stale line; the root-cause card pans on the right; the confidence arc sweeps. |
| 7 | 28.8–34.2 | Fix | The suggested patch: old line struck out, active-policy line typed in, verification checklist ticks, `PATCH READY`. | Patch panel fades and types; checklist ticks sequentially; the seal lands bottom-left; the fix-panel UI pans on the right. |
| 8 | 34.2–40.0 | Proof | 386 → 16, 95.8% reduction, 370 prevented. | Count-down animation in one centred group; ring gauge draws; severity pill flips Critical → Medium. |
| 9 | 40.0–45.2 | Proof | 519 customer failures prevented across four modes. | Counter counts up; four bars grow in sequence. |
| 10 | 45.2–50.4 | Proof | Reverified, not assumed: the same check runs again and has to pass. | Camera pans the reverification screen; a scan sweep travels down the card; a result panel ticks “Affected 386 → 16”, “Success 32% → 96%”, “Severity Critical → Medium”. |
| 11 | 50.4–55.6 | The loop | Claim → Verify → Classify → Explain → Fix → Reverify, with the three systems of record. | Node row lights sequentially while pulses travel along the connector; system pills rise. |
| 12 | 55.6–60.0 | Close | ProofLoop lockup and end card. | Logo settles with overshoot over sweeping light rays; tagline fades; end card slides up. |

## Motion system

- **Background**: procedural aurora built on a 480 × 270 numeric field and upscaled —
  drifting light pools, volumetric shafts, and a perspective floor grid. Each shot
  carries its own slow camera move (push, drift), so the frame is never static.
- **Footage**: product screenshots are cropped with a moving window, so the UI pans
  and zooms like a screen recording. The spotlight and cursor ring are placed
  through the same crop transform, so they land on the right pixel.
- **Typography**: tracked scene labels, kinetic word reveals with spring easing,
  count-ups and arcs for all numbers. No stock transitions.
- **Transitions**: each cut is a directional whip-tilt with a light streak, not a
  hard cut or a crossfade.
- **Palette**: cold near-black navy in the claim, indigo for detection, emerald for
  proof, violet for the loop.

## Score

- 76 BPM, A-minor bed resolving to C major at the close.
- Act I: low drone, air bed, clock ticks (tension).
- Act II/III: pad chords per bar, sub pulse on every beat, soft kick, eighth-note
  arpeggio, riser into each act change.
- Act IV: resolved pad, final hit on the end card, 2 s tail.
- Whoosh on every cut, impact on each cut, gentle master with a soft clip.

## Subtitles

`proofloop-launch-v3-60s.srt` carries the story beats: the claim, “It didn't.”,
four failure modes, the verification loop, 386 → 16, 519 prevented, and
“Reality gets the final vote.”

## Production notes

- Deterministic: fixed seeds and fixed timing, so re-renders are identical.
- Offline: no fonts downloaded, no APIs, no network calls during render.
- Frames are piped straight into ffmpeg, so no intermediate image sequence is
  required for a normal run.
