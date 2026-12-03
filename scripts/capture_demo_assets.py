"""Capture the Stage 7.3 recovery assets from a running demo stack.

Produces the six script screenshots, a PDF walkthrough and a 150-second backup
video built from those frozen screens. Everything is local; nothing is uploaded.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"
SCREENSHOT_DIR = DEMO / "screenshots"
VIDEO_DIR = DEMO / "video"
SECONDS_PER_SCREEN = 25
SCREEN_COUNT = 6
VIEWPORT = "1440,1000"
CHROME_CANDIDATES = (
    Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
    Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"),
    Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    Path("/usr/bin/google-chrome"),
    Path("/usr/bin/chromium"),
)
CUSTOMER_EMAIL = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>Customer email — ProofLoop demo prop</title>
    <style>
      * { box-sizing: border-box; }
      body {
        margin: 0; min-height: 100vh; display: grid; place-items: center;
        background: #0b1120; color: #e2e8f0;
        font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
      }
      .card {
        width: 920px; border-radius: 24px; border: 1px solid #1e293b;
        background: #0f172a; padding: 44px 52px;
        box-shadow: 0 30px 80px rgba(0, 0, 0, 0.45);
      }
      .row { display: flex; align-items: center; gap: 14px; }
      .dot { width: 44px; height: 44px; border-radius: 50%; background: #334155;
        display: grid; place-items: center; font-weight: 600; color: #cbd5f5; }
      .meta { color: #94a3b8; font-size: 18px; }
      .subject { margin-top: 34px; font-size: 30px; font-weight: 600; line-height: 1.3; }
      .body { margin-top: 18px; font-size: 24px; line-height: 1.6; color: #cbd5e1; }
      .quote { margin-top: 26px; padding: 22px 26px; border-radius: 16px;
        background: #111c33; border-left: 4px solid #f87171; font-size: 24px;
        line-height: 1.6; }
      .tag { margin-top: 34px; font-size: 16px; letter-spacing: 0.18em;
        text-transform: uppercase; color: #64748b; }
    </style>
  </head>
  <body>
    <div class="card">
      <div class="row">
        <div class="dot">CT</div>
        <div>
          <div style="font-size: 22px; font-weight: 600;">Customer thread</div>
          <div class="meta">support@proofloop.demo &middot; 09:24</div>
        </div>
      </div>
      <div class="subject">Refund policy question</div>
      <div class="body">Hi — I was told refunds are only available for 14 days.</div>
      <div class="quote">&ldquo;I was told refunds are only available for 14 days, but your policy says 30.&rdquo;</div>
      <div class="tag">Customer found the failure first</div>
    </div>
  </body>
</html>
"""


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def fetch(url: str, timeout: float = 30) -> bytes:
    request = urllib.request.Request(url, headers={"Cache-Control": "no-store"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def post_json(url: str, payload: dict, timeout: float = 30) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read())


def find_chrome() -> str:
    configured = os.environ.get("CHROME_PATH")
    if configured and Path(configured).is_file():
        return configured
    for candidate in CHROME_CANDIDATES:
        if candidate.is_file():
            return str(candidate)
    found = shutil.which("chrome") or shutil.which("google-chrome")
    if found:
        return found
    raise SystemExit("Chrome not found; set CHROME_PATH to capture screenshots.")


def wait_for(url: str, attempts: int = 60) -> None:
    for _ in range(attempts):
        try:
            fetch(url, timeout=5)
            return
        except (urllib.error.URLError, TimeoutError):
            continue
    raise SystemExit(f"demo stack not reachable at {url}")


def cluster_id(api: str) -> str:
    trace = load_json(DEMO / "traces" / "policy_drift.json")
    payload = post_json(
        f"{api}/api/v1/failures/cluster", {"trace": trace, "affected_count": 386}
    )
    clusters = payload.get("clusters", [])
    if not clusters:
        raise SystemExit("backend detected no Policy Drift cluster")
    return clusters[0]["cluster_id"]


def screenshot(chrome: str, url: str, target: Path) -> None:
    with tempfile.TemporaryDirectory() as profile:
        command = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--user-data-dir={profile}",
            f"--window-size={VIEWPORT}",
            "--virtual-time-budget=30000",
            f"--screenshot={target}",
            url,
        ]
        subprocess.run(command, check=True, capture_output=True)
    if not target.is_file() or target.stat().st_size < 10_000:
        raise SystemExit(f"screenshot failed: {url}")


def build_pdf(screens: list[tuple[str, Path]]) -> Path:
    from PIL import Image, ImageDraw

    pages = []
    for title, image_path in screens:
        shot = Image.open(image_path).convert("RGB")
        width = 1120
        height = round(shot.height * width / shot.width)
        shot = shot.resize((width, height))
        page = Image.new("RGB", (1240, 1754), "white")
        page.paste(shot, ((1240 - width) // 2, 120))
        draw = ImageDraw.Draw(page)
        draw.text((80, 48), f"ProofLoop — {title}", fill=(15, 23, 42))
        draw.text(
            (80, 1630),
            "Stage 7.3 recovery walkthrough · Policy Drift · 386 → 16 · 95.8%",
            fill=(100, 116, 139),
        )
        pages.append(page)

    target = VIDEO_DIR / "walkthrough.pdf"
    pages[0].save(
        target, "PDF", save_all=True, append_images=pages[1:], resolution=144.0
    )
    return target


def build_video(images: list[Path]) -> tuple[Path, float]:
    import cv2
    import imageio_ffmpeg

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    target = VIDEO_DIR / "demo_backup.mp4"

    command = [ffmpeg, "-y"]
    for image in images:
        command += ["-loop", "1", "-t", str(SECONDS_PER_SCREEN), "-i", str(image)]

    filters: list[str] = []
    for index in range(len(images)):
        filters.append(
            f"[{index}:v]scale=1440:1000:force_original_aspect_ratio=decrease,"
            f"pad=1440:1000:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=25[v{index}]"
        )
    joined = "".join(f"[v{index}]" for index in range(len(images)))
    filters.append(f"{joined}concat=n={len(images)}:v=1:a=0[out]")

    command += [
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[out]",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-r",
        "25",
        "-movflags",
        "+faststart",
        str(target),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stderr[-2000:])
        raise SystemExit("ffmpeg failed to build the backup video")

    capture = cv2.VideoCapture(str(target))
    frames = capture.get(cv2.CAP_PROP_FRAME_COUNT)
    fps = capture.get(cv2.CAP_PROP_FPS) or 25
    capture.release()
    duration = round(frames / fps, 2)
    if abs(duration - SECONDS_PER_SCREEN * SCREEN_COUNT) > 0.5:
        raise SystemExit(f"backup video is {duration}s, expected 150s")
    return target, duration


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frontend", default="http://localhost:3000")
    parser.add_argument("--api", default="http://localhost:8000")
    args = parser.parse_args(argv)

    chrome = find_chrome()
    wait_for(f"{args.api}/health")
    wait_for(f"{args.frontend}/")

    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)

    prop = SCREENSHOT_DIR / "customer-complaint.html"
    prop.write_text(CUSTOMER_EMAIL, encoding="utf-8")

    cluster = cluster_id(args.api)
    screens: list[tuple[str, Path, str]] = [
        (
            "Customer complaint",
            SCREENSHOT_DIR / "01-customer-complaint.png",
            f"file:///{prop.as_posix()}",
        ),
        ("Dashboard", SCREENSHOT_DIR / "02-dashboard.png", f"{args.frontend}/"),
        (
            "Failure Explorer",
            SCREENSHOT_DIR / "03-failure-explorer.png",
            f"{args.frontend}/failures/{cluster}",
        ),
        (
            "Evidence Viewer",
            SCREENSHOT_DIR / "04-evidence-viewer.png",
            f"{args.frontend}/evidence/{cluster}",
        ),
        (
            "Fix Panel",
            SCREENSHOT_DIR / "05-fix-panel.png",
            f"{args.frontend}/fixes/{cluster}",
        ),
        (
            "Before/After View",
            SCREENSHOT_DIR / "06-before-after.png",
            f"{args.frontend}/before-after/{cluster}",
        ),
    ]

    for label, target, url in screens:
        print(f"capturing {label}…")
        screenshot(chrome, url, target)

    published = [(label, target) for label, target, _ in screens]
    pdf = build_pdf(published)
    video, duration = build_video([target for _, target in published])

    manifest = {
        "version": "Stage 7.3",
        "deterministic": True,
        "file": video.name,
        "pdf": pdf.name,
        "duration_seconds": int(round(duration)),
        "seconds_per_screen": SECONDS_PER_SCREEN,
        "resolution": VIEWPORT.replace(",", "x"),
        "screens": [label for label, _ in published],
    }
    (VIDEO_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    print(f"Recovery assets OK: {len(screens)} screenshots, {pdf.name}, {duration}s video.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
