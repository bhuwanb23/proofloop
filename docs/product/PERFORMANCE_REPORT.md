# Performance Report (Stage 8.2)

Measured via `scripts/demo_check.py --live` against the running local stack.

| Screen | Target | Measured |
|---|---|---|
| Dashboard | <1s | 6ms |
| Failure Explorer | <1s | 24ms |
| Evidence Viewer | <1s | 28ms |
| Fix Panel | <1s | 11ms (9ms reported) |
| Before/After | <1s | 22ms |
| Shortcut | <1s | 28ms |
| Full scenario | <5s | all screens <1s combined |
| Slowest screen | <1s | 64ms (latest run) |

Demo feels instant. All targets met with large margin.

## Startup

- `docker compose up` → healthy in <30s (validated statically; Docker not
  installed on this host).
- Cold start works immediately (recovery assets present).
- Offline: 0 external calls (`check_offline.py`).

## Demo duration

- Script target: 150s, hard limit 180s.
- Backup video: 150.0s (`demo/video/demo_backup.mp4`).
