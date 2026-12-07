"""Export the ProofLoop brand SVGs to crisp PNGs using headless Chrome.

Usage:
    python scripts/export_brand.py            # export everything
    python scripts/export_brand.py --only logo
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "brand"
OUT = BRAND / "exports" / "png"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

# (source svg, output name, width css px, transparent)
ASSETS: list[tuple[str, str, int, bool]] = [
    # Logos
    ("logo/proofloop-mark.svg", "proofloop-mark-1024", 1024, True),
    ("logo/proofloop-mark.svg", "proofloop-mark-512", 512, True),
    ("logo/proofloop-mark.svg", "proofloop-mark-256", 256, True),
    ("logo/proofloop-mark-mono.svg", "proofloop-mark-mono-1024", 1024, True),
    ("logo/proofloop-mark-reverse.svg", "proofloop-mark-reverse-1024", 1024, True),
    ("logo/proofloop-logo-horizontal.svg", "proofloop-logo-horizontal-2800", 2800, True),
    ("logo/proofloop-logo-horizontal.svg", "proofloop-logo-horizontal-1400", 1400, True),
    ("logo/proofloop-logo-stacked.svg", "proofloop-logo-stacked-1600", 1600, True),
    ("logo/proofloop-wordmark.svg", "proofloop-wordmark-2400", 2400, True),
    ("logo/proofloop-app-icon.svg", "proofloop-app-icon-1024", 1024, True),
    ("logo/proofloop-app-icon.svg", "proofloop-app-icon-512", 512, True),
    ("logo/proofloop-favicon.svg", "proofloop-favicon-256", 256, True),
    ("logo/proofloop-favicon.svg", "proofloop-favicon-64", 64, True),
    # Diagrams
    ("diagrams/01-architecture.svg", "01-architecture-3200", 3200, False),
    ("diagrams/02-verification-pipeline.svg", "02-verification-pipeline-3200", 3200, False),
    ("diagrams/03-failure-taxonomy.svg", "03-failure-taxonomy-3200", 3200, False),
    ("diagrams/04-impact.svg", "04-impact-3200", 3200, False),
    ("diagrams/05-claim-lifecycle.svg", "05-claim-lifecycle-3200", 3200, False),
    ("social/og-image.svg", "proofloop-og-1200", 1200, False),
    ("brand-board.svg", "proofloop-brand-board-2400", 2400, False),
]

SIZE_RE = re.compile(r'width="(\d+)"\s+height="(\d+)"')


def svg_size(svg: str) -> tuple[int, int]:
    match = SIZE_RE.search(svg[:400])
    if not match:
        raise ValueError("SVG is missing width/height attributes")
    return int(match.group(1)), int(match.group(2))


def wrap_html(svg: str, width: int, height: int) -> str:
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg).strip()
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
  html, body {{ margin: 0; padding: 0; width: {width}px; height: {height}px; overflow: hidden; background: transparent; }}
  svg {{ display: block; width: {width}px !important; height: {height}px !important; }}
</style></head><body>{svg}</body></html>"""


def render(svg_path: Path, out_path: Path, width: int, transparent: bool) -> tuple[int, int]:
    svg = svg_path.read_text(encoding="utf-8")
    sw, sh = svg_size(svg)
    height = round(width * sh / sw)
    html = wrap_html(svg, width, height)

    with tempfile.TemporaryDirectory(prefix="proofloop-brand-") as tmp:
        tmp_dir = Path(tmp)
        html_path = tmp_dir / "asset.html"
        html_path.write_text(html, encoding="utf-8")
        profile = tmp_dir / "chrome-profile"
        args = [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
            f"--user-data-dir={profile}",
            f"--force-device-scale-factor=2",
            f"--window-size={width},{height}",
            f"--screenshot={out_path.as_posix()}",
            html_path.as_uri(),
        ]
        if transparent:
            args.insert(-1, "--default-background-color=00000000")
        subprocess.run(args, check=True, capture_output=True, text=True, timeout=90)

    # Chrome occasionally needs a beat before the file is flushed.
    for _ in range(20):
        if out_path.exists() and out_path.stat().st_size > 0:
            break
        time.sleep(0.05)
    if not out_path.exists():
        raise RuntimeError(f"Chrome did not write {out_path}")

    with Image.open(out_path) as im:
        return im.size


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", choices=["logo", "diagrams", "social", "all"], default="all")
    args = parser.parse_args()

    if not CHROME.exists():
        print(f"Chrome not found at {CHROME}", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)

    selected = []
    for src, name, width, transparent in ASSETS:
        group = src.split("/")[0]
        if args.only == "all" or group.startswith(args.only):
            selected.append((src, name, width, transparent))

    failures = 0
    rendered = 0
    skipped = 0
    for src, name, width, transparent in selected:
        svg_path = BRAND / src
        if not svg_path.exists():
            skipped += 1
            print(f"SKIP  {name}  (missing {src})")
            continue
        out_path = OUT / f"{name}.png"
        try:
            size = render(svg_path, out_path, width, transparent)
            rendered += 1
            print(f"OK    {name}.png  {size[0]}x{size[1]}")
        except Exception as exc:  # noqa: BLE001 - report and continue
            failures += 1
            print(f"FAIL  {name}: {exc}", file=sys.stderr)

    print(f"\nExported {rendered}/{len(selected) - skipped} assets ({skipped} skipped) to {OUT.relative_to(ROOT)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
