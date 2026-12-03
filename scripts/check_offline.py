"""Prove the demo path never needs the internet.

Scans runtime sources for external hosts, verifies every demo asset is local,
checks that the published trace copies match `demo/`, and that the compose file
does not inject external API keys.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"
PUBLIC = ROOT / "frontend" / "public"
COMPOSE = ROOT / "docker-compose.yml"

RUNTIME_ROOTS = (
    ROOT / "backend",
    ROOT / "frontend" / "app",
    ROOT / "frontend" / "components",
    ROOT / "frontend" / "lib",
)
RUNTIME_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx", ".css"}
URL_PATTERN = re.compile(r"https?://([^/\s\"'<>)\]]+)")
ALLOWED_HOSTS = {"localhost", "127.0.0.1"}
ALLOWED_FILES = {
    # Live Stripe mode exists but is opt-in via an API key; the demo never
    # passes a key, so FixtureStripeSource is always used.
    ROOT / "backend" / "connectors" / "stripe_source.py",
}
EXTERNAL_KEY_MARKERS = ("STRIPE_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY")
SHORTCUTS = {
    "healthy": "healthy",
    "policy-drift": "drift",
    "fixed": "fixed",
}
ABSOLUTE_LINK = re.compile(r"(?:href|src)=\"https?://|url=https?://", re.IGNORECASE)


def runtime_files() -> list[Path]:
    files: list[Path] = []
    for root in RUNTIME_ROOTS:
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if path.is_file() and path.suffix in RUNTIME_SUFFIXES:
                files.append(path)
    return sorted(files)


def external_hosts() -> tuple[list[str], int]:
    errors: list[str] = []
    scanned = 0
    for path in runtime_files():
        scanned += 1
        if path in ALLOWED_FILES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for match in URL_PATTERN.finditer(text):
            host = match.group(1).split(":")[0]
            if host not in ALLOWED_HOSTS:
                relative = path.relative_to(ROOT)
                errors.append(f"{relative}: external host {host}")
    return errors, scanned


def demo_assets() -> tuple[list[str], int]:
    errors: list[str] = []

    for path in sorted(DEMO.rglob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in {path.relative_to(ROOT)}: {exc}")

    canonical = sorted((DEMO / "traces").glob("*.json"))
    published_dir = PUBLIC / "demo" / "traces"
    for source in canonical:
        published = published_dir / source.name
        if not published.is_file():
            errors.append(f"missing published trace {published.relative_to(ROOT)}")
        elif published.read_bytes() != source.read_bytes():
            errors.append(f"published trace drifted: {published.relative_to(ROOT)}")

    return errors, len(canonical)


def compose_is_keyless() -> list[str]:
    if not COMPOSE.is_file():
        return ["missing docker-compose.yml"]
    text = COMPOSE.read_text(encoding="utf-8")
    return [f"docker-compose.yml still passes {marker}" for marker in EXTERNAL_KEY_MARKERS if marker in text]


def shortcuts() -> list[str]:
    errors: list[str] = []
    route = ROOT / "frontend" / "app" / "open" / "[mode]" / "route.ts"
    if not route.is_file():
        return [f"missing shortcut route {route.relative_to(ROOT)}"]
    text = route.read_text(encoding="utf-8")
    for shortcut, mode in SHORTCUTS.items():
        if (
            f'"{shortcut}": "{mode}"' not in text
            and f"{shortcut}: \"{mode}\"" not in text
        ):
            errors.append(f"shortcut {shortcut} does not open the {mode} mode")
    if ABSOLUTE_LINK.search(text):
        errors.append("shortcut route references an absolute URL")
    return errors


def main() -> int:
    errors: list[str] = []

    url_errors, scanned = external_hosts()
    errors.extend(url_errors)

    asset_errors, trace_count = demo_assets()
    errors.extend(asset_errors)

    errors.extend(compose_is_keyless())
    errors.extend(shortcuts())

    if errors:
        print("Offline demo check failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"Offline demo OK: {scanned} runtime files scanned, "
        f"{trace_count} local traces published, 0 external calls."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
