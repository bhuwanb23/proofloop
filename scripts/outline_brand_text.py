"""Outline the ProofLoop wordmark and tagline so the logo SVGs are font-independent.

Replaces the live <text> nodes in the three logo lockups with <path> outlines
generated from the Segoe UI Bold / Semibold fonts.
"""

from __future__ import annotations

import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = Path(r"C:\Windows\Fonts")
BOLD = FONT_DIR / "segoeuib.ttf"
SEMIBOLD = FONT_DIR / "seguisb.ttf"


def outline(text: str, font_path: Path, size: float, tracking: float) -> tuple[str, float]:
    """Return (path data in font units, advance width in px)."""
    font = TTFont(font_path)
    upm = font["head"].unitsPerEm
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    hmtx = font["hmtx"]
    scale = size / upm
    tracking_units = tracking / scale

    parts: list[str] = []
    cursor = 0.0
    for char in text:
        glyph_name = cmap[ord(char)]
        pen = SVGPathPen(glyph_set, ntos=lambda v: f"{v:.0f}")
        glyph_set[glyph_name].draw(pen)
        commands = pen.getCommands()
        if commands:
            parts.append(f"<g transform='translate({cursor:.0f} 0)'><path d='{commands}'/></g>")
        cursor += hmtx[glyph_name][0] + tracking_units

    width_px = cursor * scale
    return "".join(parts), width_px


def outlined_markup(
    text: str,
    font_path: Path,
    size: float,
    tracking: float,
    x: float,
    y: float,
    fill: str,
    anchor: str = "start",
) -> str:
    inner, width_px = outline(text, font_path, size, tracking)
    if anchor == "middle":
        x = x - width_px / 2
    # Both Segoe UI faces use a 2048 unit em square.
    scale = size / 2048
    return (
        f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.6f} -{scale:.6f})" '
        f'fill="{fill}">{inner}</g>'
    )


def replace_text(path: Path, pattern: str, replacement: str) -> None:
    source = path.read_text(encoding="utf-8")
    updated, count = re.subn(pattern, replacement, source, count=1, flags=re.S)
    if count != 1:
        raise SystemExit(f"Could not replace text in {path.name}")
    path.write_text(updated, encoding="utf-8")


def main() -> None:
    # Segoe UI Bold wordmark, letter-spacing -5px at 150px; -3.2 at 96; -5.5 at 156.
    wordmark_150 = outlined_markup(
        "ProofLoop", BOLD, 150, -5, 486, 238, "#0B1220"
    )
    tagline_21 = outlined_markup(
        "REALITY VERIFICATION FOR AI", SEMIBOLD, 21, 6.4, 490, 300, "#7A8494"
    )
    horizontal = ROOT / "brand/logo/proofloop-logo-horizontal.svg"
    replace_text(
        horizontal,
        r'<text x="486" y="238"[^>]*>ProofLoop</text>',
        wordmark_150,
    )
    replace_text(
        horizontal,
        r'<text x="490" y="300"[^>]*>REALITY VERIFICATION FOR AI</text>',
        tagline_21,
    )

    wordmark_96 = outlined_markup(
        "ProofLoop", BOLD, 96, -3.2, 400, 470, "#0B1220", anchor="middle"
    )
    tagline_19 = outlined_markup(
        "REALITY VERIFICATION FOR AI", SEMIBOLD, 19, 5.8, 400, 528, "#7A8494", anchor="middle"
    )
    stacked = ROOT / "brand/logo/proofloop-logo-stacked.svg"
    replace_text(
        stacked,
        r'<text x="400" y="470"[^>]*>ProofLoop</text>',
        wordmark_96,
    )
    replace_text(
        stacked,
        r'<text x="400" y="528"[^>]*>REALITY VERIFICATION FOR AI</text>',
        tagline_19,
    )

    wordmark_156 = outlined_markup(
        "ProofLoop", BOLD, 156, -5.5, 600, 196, "#0B1220", anchor="middle"
    )
    wordmark_file = ROOT / "brand/logo/proofloop-wordmark.svg"
    replace_text(
        wordmark_file,
        r'<text x="600" y="196"[^>]*>ProofLoop</text>',
        wordmark_156,
    )

    print("Outlined wordmark and tagline in 3 logo files.")


if __name__ == "__main__":
    main()
