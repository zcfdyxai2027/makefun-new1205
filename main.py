#!/usr/bin/env python3
"""World in Brief - December 5, 2026 Global News Infographic Generator.

Generates a deterministic 1024x1024 RGB PNG editorial briefing using Pillow
with 2x supersampling (2048x2048 -> 1024x1024 LANCZOS) and an Asymmetric
Swiss Grid layout inspired by The Economist and Monocle print editions.
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None  # type: ignore[assignment]
    ImageDraw = None  # type: ignore[assignment]
    ImageFont = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Color Palette (Print Editorial Warm Paper & Forest Ink)
# ---------------------------------------------------------------------------
BG_PAPER = "#F5F2EB"
CARD_BG = "#FCFBF8"
INK_PRIMARY = "#142D26"
INK_SECONDARY = "#2B3E4B"
ACCENT_RED = "#C74B32"
ACCENT_AMBER = "#C48A3A"
ACCENT_SAFE = "#3E7C6B"
RULE_COLOR = "#D6CFC2"
MUTED_TEXT = "#646D73"

# Subtle editorial tints for diagrams
ILLUS_BG = "#EFECE3"
ILLUS_BG_ALT = "#F3F0E8"
ILLUS_GRID = "#D9D2C4"
LAND_FILL = "#D6D1C2"
LAND_OUTLINE = "#8C8778"
RADAR_BG = "#142D26"
RADAR_LINE = "#2E5A4E"
RADAR_SWEEP = (62, 124, 107, 92)
RED_WASH = (199, 75, 50, 42)
SAFE_LIGHT = "#D9EAE4"
SEA_DARK = "#17322B"
SEA_WAVE = "#346356"
WAVE_1 = "#2B3E4B"
WAVE_2 = "#4A6878"
WAVE_3 = "#7E9AA6"
WHITE = "#FFFFFF"
OFF_WHITE = "#F5F2EB"

# ---------------------------------------------------------------------------
# Canvas Dimensions (2x Supersampling)
# ---------------------------------------------------------------------------
W = 2048
H = 2048
OUT_W = 1024
OUT_H = 1024

# ---------------------------------------------------------------------------
# News Dispatches - Saturday, Dec 5, 2026
# ---------------------------------------------------------------------------
DISPATCHES = [
    {
        "num": "01",
        "kicker": "TOP STORY · ASIA-PACIFIC",
        "headline": "Papua clashes leave 62 dead as Indonesia orders security inquiry",
        "body": (
            "Deadly unrest across Jayapura, Paniai and Wamena has killed 62 "
            "people and injured nearly 70. President Prabowo Subianto ordered "
            "a comprehensive probe and dispatched top security officials to "
            "restore order."
        ),
        "sources": "Sources: AP News, Straits Times",
        "accent": ACCENT_RED,
    },
    {
        "num": "02",
        "kicker": "EUROPE & SECURITY",
        "headline": "Blast at Russia's Sarov nuclear center kills five",
        "body": (
            "An explosion in a non-nuclear industrial wing of Russia's premier "
            "military nuclear research facility killed five workers. Officials "
            "said conventional munitions were involved with no radiation threat."
        ),
        "sources": "Sources: Reuters, CFR",
        "accent": INK_PRIMARY,
    },
    {
        "num": "03",
        "kicker": "AMERICAS",
        "headline": "Cuba scrambles jets as mystery plane drops leaflets over Havana",
        "body": (
            "Cuban air defenses launched fighter jets after an unidentified "
            "light aircraft violated airspace and scattered anti-government "
            "flyers urging free elections and free speech across the capital."
        ),
        "sources": "Sources: AP News, BBC",
        "accent": INK_SECONDARY,
    },
    {
        "num": "04",
        "kicker": "MARKETS & AI",
        "headline": "Wall Street slides on AI revenue jitters and tech rotation",
        "body": (
            "US equities retreated as the S&P 500 fell roughly 1% and the "
            "Nasdaq dropped nearly 2%, driven by reports of OpenAI revenue "
            "pressures and investor rotation out of high-flying AI leaders."
        ),
        "sources": "Sources: Reuters, Bloomberg",
        "accent": ACCENT_RED,
    },
    {
        "num": "05",
        "kicker": "MIDDLE EAST",
        "headline": "US F-16 crashes near Hormuz; Saudi defenses down missile",
        "body": (
            "A US Air Force F-16 fighter went down near the Strait of Hormuz "
            "with the pilot safely ejected and rescued. Separately, Saudi-led "
            "air defenses intercepted a cruise missile headed toward Riyadh."
        ),
        "sources": "Sources: AP News, Al Jazeera",
        "accent": INK_SECONDARY,
    },
    {
        "num": "06",
        "kicker": "DIPLOMACY & UN",
        "headline": "Putin expected to skip Miami G20; UN warns on Gaza floods",
        "body": (
            "President Trump said he does not expect Vladimir Putin at the "
            "Dec 14-15 G20 summit in Miami. Meanwhile, UN chief Guterres urged "
            "emergency shelter aid as severe floods batter displaced families "
            "in Gaza."
        ),
        "sources": "Sources: Straits Times, UN News",
        "accent": ACCENT_AMBER,
    },
]

# ---------------------------------------------------------------------------
# Cross-Platform Font Loader with Deterministic Caching & Fallback
# ---------------------------------------------------------------------------
FONT_CANDIDATES: Dict[str, List[Tuple[str, int]]] = {
    "serif_bold": [
        ("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", 0),
        ("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf", 0),
        ("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", 0),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 0),
        ("/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf", 0),
    ],
    "serif_reg": [
        ("/System/Library/Fonts/Supplemental/Georgia.ttf", 0),
        ("/System/Library/Fonts/Supplemental/Times New Roman.ttf", 0),
        ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", 0),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 0),
        ("/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf", 0),
    ],
    "sans_bold": [
        ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
        ("/System/Library/Fonts/Helvetica.ttc", 1),
        ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 0),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 0),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
        ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", 0),
    ],
    "sans_reg": [
        ("/System/Library/Fonts/HelveticaNeue.ttc", 0),
        ("/System/Library/Fonts/Helvetica.ttc", 0),
        ("/System/Library/Fonts/Supplemental/Arial.ttf", 0),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 0),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
        ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", 0),
    ],
}

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}


def load_font(family: str, size: int) -> ImageFont.ImageFont:
    """Load a font deterministically with safe fallback to Pillow default."""
    size = max(8, int(size))
    key = (family, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    override = os.environ.get("NEWS_FONT_OVERRIDE", "").strip()
    if override == "__DEFAULT__":
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:
            font = ImageFont.load_default()
        _FONT_CACHE[key] = font
        return font

    if override and os.path.isfile(override):
        try:
            font = ImageFont.truetype(override, size=size)
            _FONT_CACHE[key] = font
            return font
        except OSError:
            pass

    for path, idx in FONT_CANDIDATES.get(family, []):
        if os.path.isfile(path):
            try:
                font = ImageFont.truetype(path, size=size, index=idx)
                _FONT_CACHE[key] = font
                return font
            except OSError:
                continue

    try:
        font = ImageFont.load_default(size=size)
    except TypeError:
        font = ImageFont.load_default()
    _FONT_CACHE[key] = font
    return font


# ---------------------------------------------------------------------------
# Safe Typography & Layout Engine (Zero-Crash, 8% Safety Margin)
# ---------------------------------------------------------------------------
def measure_text(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont
) -> Tuple[int, int]:
    """Return rendered (width, height) of a single line of text."""
    if not text:
        return (0, 0)
    bbox = draw.textbbox((0, 0), text, font=font)
    return (max(0, bbox[2] - bbox[0]), max(0, bbox[3] - bbox[1]))


def measure_line_height(
    draw: ImageDraw.ImageDraw, font: ImageFont.ImageFont, factor: float = 1.25
) -> int:
    """Compute a consistent line height for a given font."""
    _, h = measure_text(draw, "Ag", font)
    return max(10, int(round(max(h, 10) * factor)))


def truncate_to_width(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int
) -> str:
    """Truncate text cleanly with ellipsis so it never exceeds max_w."""
    if max_w <= 0:
        return ""
    w, _ = measure_text(draw, text, font)
    if w <= max_w:
        return text
    ell = "..."
    ew, _ = measure_text(draw, ell, font)
    if ew >= max_w:
        return ""
    lo, hi = 0, len(text)
    best = ""
    while lo <= hi:
        mid = (lo + hi) // 2
        cand = text[:mid].rstrip(" ,;:-") + ell
        cw, _ = measure_text(draw, cand, font)
        if cw <= max_w:
            best = cand
            lo = mid + 1
        else:
            hi = mid - 1
    return best or ell


def fit_single_line(
    draw: ImageDraw.ImageDraw,
    text: str,
    family: str,
    max_size: int,
    min_size: int,
    max_w: int,
    safety: float = 0.92,
) -> Tuple[ImageFont.ImageFont, str]:
    """Shrink font down to min_size to fit within safe_w; truncate if needed."""
    safe_w = max(12, int(max_w * safety))
    for sz in range(max_size, max(min_size, 8) - 1, -1):
        font = load_font(family, sz)
        w, _ = measure_text(draw, text, font)
        if w <= safe_w:
            return (font, text)
    font = load_font(family, max(min_size, 8))
    return (font, truncate_to_width(draw, text, font, safe_w))


def wrap_text(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int
) -> List[str]:
    """Word-wrap text within max_w; splits overly long tokens safely."""
    words = text.split()
    if not words:
        return []
    lines: List[str] = []
    cur = ""
    for word in words:
        cand = f"{cur} {word}".strip() if cur else word
        w, _ = measure_text(draw, cand, font)
        if w <= max_w:
            cur = cand
            continue
        if cur:
            lines.append(cur)
            cur = ""
        # Check if the single word fits on its own line
        ww, _ = measure_text(draw, word, font)
        if ww <= max_w:
            cur = word
        else:
            # Split long token by characters
            part = ""
            for ch in word:
                pw, _ = measure_text(draw, part + ch, font)
                if pw <= max_w or not part:
                    part += ch
                else:
                    lines.append(part)
                    part = ch
            cur = part
    if cur:
        lines.append(cur)
    return lines


def layout_block(
    draw: ImageDraw.ImageDraw,
    text: str,
    family: str,
    max_size: int,
    min_size: int,
    max_w: int,
    max_h: int,
    line_factor: float = 1.28,
    max_lines: Optional[int] = None,
    safety: float = 0.92,
) -> Tuple[ImageFont.ImageFont, List[str], int]:
    """Adaptively size and wrap a text block inside (max_w, max_h)."""
    safe_w = max(16, int(max_w * safety))
    min_sz = max(8, min_size)

    for sz in range(max_size, min_sz - 1, -1):
        font = load_font(family, sz)
        lh = measure_line_height(draw, font, line_factor)
        lines = wrap_text(draw, text, font, safe_w)
        if max_lines is not None and len(lines) > max_lines:
            continue
        if len(lines) * lh <= max_h:
            return (font, lines, lh)

    # Graceful fallback at min_size with height-budget truncation
    font = load_font(family, min_sz)
    lh = measure_line_height(draw, font, line_factor)
    lines = wrap_text(draw, text, font, safe_w)
    budget_lines = max(1, max_h // max(lh, 1))
    if max_lines is not None:
        budget_lines = min(budget_lines, max_lines)
    if len(lines) > budget_lines:
        kept = lines[:budget_lines]
        kept[-1] = truncate_to_width(draw, kept[-1], font, safe_w)
        lines = kept
    return (font, lines, lh)


def draw_text_lines(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    lines: Sequence[str],
    font: ImageFont.ImageFont,
    line_h: int,
    fill: str,
) -> int:
    """Draw wrapped lines and return final y bottom."""
    cur_y = y
    for line in lines:
        draw.text((x, cur_y), line, font=font, fill=fill)
        cur_y += line_h
    return cur_y


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.ImageFont,
    fill: str,
) -> None:
    """Draw text visually centered at (cx, cy) using exact bbox offsets."""
    if not text:
        return
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = cx - tw / 2.0 - bbox[0]
    ty = cy - th / 2.0 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=fill)


# ---------------------------------------------------------------------------
# Vector Drawing Helpers
# ---------------------------------------------------------------------------
def alpha_overlay(
    base_rgba: Image.Image, draw_fn
) -> Image.Image:
    """Composite semi-transparent vector shapes onto an RGBA layer cleanly."""
    overlay = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    draw_fn(od)
    return Image.alpha_composite(base_rgba, overlay)


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    fill: str,
    width: int = 2,
    dash: int = 10,
    gap: int = 8,
) -> None:
    """Draw a deterministic dashed line from p1 to p2."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist <= 0.01:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line(
            [(x1 + ux * pos, y1 + uy * pos), (x1 + ux * end, y1 + uy * end)],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def draw_star(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int,
    fill: str,
    outline: Optional[str] = None,
    width: int = 2,
) -> None:
    """Draw an N-pointed star polygon centered at (cx, cy)."""
    verts: List[Tuple[float, float]] = []
    for i in range(points * 2):
        ang = math.radians(-90 + i * (180.0 / points))
        r = r_outer if i % 2 == 0 else r_inner
        verts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(verts, fill=fill, outline=outline)
    if outline and width > 1:
        draw.line(verts + [verts[0]], fill=outline, width=width, joint="curve")


def draw_pill(
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    text: str,
    bg: str,
    fg: str,
    max_font: int = 20,
    min_font: int = 12,
    border: Optional[str] = None,
) -> None:
    """Draw a rounded pill badge with auto-fitted centered text."""
    x1, y1, x2, y2 = box
    radius = max(4, (y2 - y1) // 2)
    draw.rounded_rectangle(box, radius=radius, fill=bg, outline=border, width=2 if border else 0)
    font, fitted = fit_single_line(
        draw, text, "sans_bold", max_font, min_font, (x2 - x1) - 16, safety=0.92
    )
    draw_centered_text(draw, (x1 + x2) / 2.0, (y1 + y2) / 2.0, fitted, font, fg)


# ---------------------------------------------------------------------------
# Masthead & Footer
# ---------------------------------------------------------------------------
def draw_masthead(draw: ImageDraw.ImageDraw) -> None:
    """Render editorial masthead in (64, 48, 1984, 248)."""
    x1, y1, x2, y2 = 64, 48, 1984, 248

    # Top double rail: 4px forest ink + 1px warm rule
    draw.rectangle([x1, y1, x2, y1 + 4], fill=INK_PRIMARY)
    draw.line([(x1, y1 + 10), (x2, y1 + 10)], fill=RULE_COLOR, width=2)

    # Right date badge block
    badge_x1, badge_y1, badge_x2, badge_y2 = 1528, y1 + 26, x2, y2 - 24
    draw.rectangle([badge_x1, badge_y1, badge_x2, badge_y2], fill=INK_PRIMARY)
    # 8px terracotta left accent bar
    draw.rectangle([badge_x1, badge_y1, badge_x1 + 8, badge_y2], fill=ACCENT_RED)

    badge_inner_x = badge_x1 + 26
    badge_inner_w = (badge_x2 - badge_x1) - 42
    f_date, t_date = fit_single_line(
        draw, "DEC 05, 2026", "serif_bold", 44, 24, badge_inner_w
    )
    draw.text((badge_inner_x, badge_y1 + 24), t_date, font=f_date, fill=WHITE)

    f_ed, t_ed = fit_single_line(
        draw, "SATURDAY EDITION · NO. 339", "sans_bold", 20, 13, badge_inner_w
    )
    draw.text((badge_inner_x, badge_y1 + 88), t_ed, font=f_ed, fill=RULE_COLOR)

    # Left masthead title & subtitle
    left_w = badge_x1 - x1 - 36
    f_title, t_title = fit_single_line(
        draw, "WORLD IN BRIEF", "serif_bold", 84, 48, left_w
    )
    draw.text((x1, y1 + 28), t_title, font=f_title, fill=INK_PRIMARY)

    f_sub, t_sub = fit_single_line(
        draw,
        "THE GLOBAL BRIEFING · SIX DISPATCHES THAT DEFINED THE DAY",
        "sans_bold",
        21,
        13,
        left_w,
    )
    draw.text((x1 + 2, y1 + 132), t_sub, font=f_sub, fill=MUTED_TEXT)

    # Bottom 2px solid closing rule
    draw.rectangle([x1, y2 - 2, x2, y2], fill=INK_PRIMARY)


def draw_footer(draw: ImageDraw.ImageDraw) -> None:
    """Render footer strip in (64, 1966, 1984, 2016)."""
    x1, y1, x2, y2 = 64, 1966, 1984, 2016
    draw.line([(x1, y1), (x2, y1)], fill=RULE_COLOR, width=2)

    right_text = "DEC 05, 2026 · GLOBAL EDITION"
    f_right, t_right = fit_single_line(draw, right_text, "sans_bold", 19, 12, 460)
    rw, rh = measure_text(draw, t_right, f_right)
    ry = y1 + (y2 - y1 - rh) // 2 + 2
    draw.text((x2 - rw, ry), t_right, font=f_right, fill=INK_PRIMARY)

    left_text = (
        "SOURCES: AP NEWS · REUTERS · BLOOMBERG · BBC · "
        "STRAITS TIMES · AL JAZEERA · CFR · UN NEWS"
    )
    left_max_w = (x2 - x1) - rw - 40
    f_left, t_left = fit_single_line(draw, left_text, "sans_reg", 18, 11, left_max_w)
    _, lh = measure_text(draw, t_left, f_left)
    ly = y1 + (y2 - y1 - lh) // 2 + 2
    draw.text((x1, ly), t_left, font=f_left, fill=MUTED_TEXT)


# ---------------------------------------------------------------------------
# Card Chrome & Text Block Helper
# ---------------------------------------------------------------------------
def draw_card_frame(
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    top_accent: str,
    top_bar_h: int = 6,
) -> None:
    """Draw card background, subtle border, and top editorial bar."""
    x1, y1, x2, y2 = box
    draw.rectangle([x1, y1, x2, y2], fill=CARD_BG, outline=RULE_COLOR, width=2)
    draw.rectangle([x1, y1, x2, y1 + top_bar_h], fill=top_accent)


def draw_card_copy(
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    item: Dict[str, str],
    headline_max: int,
    headline_min: int,
    body_max: int,
    body_min: int,
    headline_max_lines: int = 4,
) -> None:
    """Render kicker, headline, body, and bottom-anchored source inside box."""
    x1, y1, x2, y2 = box
    col_w = x2 - x1

    # 1. Kicker line (number pill + section title)
    kicker_txt = f"{item['num']}  ·  {item['kicker']}"
    f_kick, t_kick = fit_single_line(draw, kicker_txt, "sans_bold", 19, 12, col_w)
    draw.text((x1, y1), t_kick, font=f_kick, fill=item["accent"])
    _, kh = measure_text(draw, t_kick, f_kick)

    # 2. Reserve bottom strip for source attribution
    f_src, t_src = fit_single_line(draw, item["sources"], "sans_reg", 18, 11, col_w)
    _, sh = measure_text(draw, t_src, f_src)
    src_y = y2 - sh - 2
    draw.line([(x1, src_y - 12), (x1 + min(col_w, 120), src_y - 12)], fill=RULE_COLOR, width=2)
    draw.text((x1, src_y), t_src, font=f_src, fill=MUTED_TEXT)

    # 3. Compute vertical budget for headline + body
    avail_top = y1 + kh + 14
    avail_bottom = src_y - 22
    total_avail = max(60, avail_bottom - avail_top)

    hl_budget = int(total_avail * 0.44)
    f_hl, hl_lines, hl_lh = layout_block(
        draw,
        item["headline"],
        "serif_bold",
        headline_max,
        headline_min,
        col_w,
        hl_budget,
        line_factor=1.18,
        max_lines=headline_max_lines,
    )
    hl_end_y = draw_text_lines(draw, x1, avail_top, hl_lines, f_hl, hl_lh, INK_PRIMARY)

    # 4. Body copy in remaining vertical budget
    body_top = hl_end_y + 12
    body_budget = max(30, avail_bottom - body_top)
    f_body, body_lines, body_lh = layout_block(
        draw,
        item["body"],
        "sans_reg",
        body_max,
        body_min,
        col_w,
        body_budget,
        line_factor=1.32,
    )
    draw_text_lines(draw, x1, body_top, body_lines, f_body, body_lh, INK_SECONDARY)


# ---------------------------------------------------------------------------
# Card 1 Illustration: Papua Archipelago Alert Map
# ---------------------------------------------------------------------------
def draw_illus_papua(base_img: Image.Image, box: Tuple[int, int, int, int]) -> None:
    """Papua stylized map, dashed lat/lon grid, 3 alert ripples, casualty block."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    layer = Image.new("RGBA", (w, h), (239, 236, 227, 255))
    d = ImageDraw.Draw(layer)

    # Subtle map border
    d.rectangle([0, 0, w - 1, h - 1], outline=RULE_COLOR, width=2)

    # Dashed latitude / longitude grid
    for gx in range(72, w - 30, 88):
        draw_dashed_line(d, (gx, 12), (gx, h - 12), ILLUS_GRID, width=2, dash=8, gap=8)
    for gy in range(64, h - 30, 82):
        draw_dashed_line(d, (12, gy), (w - 12, gy), ILLUS_GRID, width=2, dash=8, gap=8)

    # Stylized Papua / New Guinea island polygon + Bird's Head peninsula
    main_island = [
        (int(w * 0.08), int(h * 0.34)),
        (int(w * 0.16), int(h * 0.24)),
        (int(w * 0.27), int(h * 0.27)),
        (int(w * 0.30), int(h * 0.37)),
        (int(w * 0.42), int(h * 0.34)),
        (int(w * 0.56), int(h * 0.30)),
        (int(w * 0.74), int(h * 0.34)),
        (int(w * 0.90), int(h * 0.44)),
        (int(w * 0.94), int(h * 0.56)),
        (int(w * 0.82), int(h * 0.62)),
        (int(w * 0.68), int(h * 0.58)),
        (int(w * 0.54), int(h * 0.65)),
        (int(w * 0.38), int(h * 0.60)),
        (int(w * 0.26), int(h * 0.52)),
        (int(w * 0.14), int(h * 0.48)),
    ]
    d.polygon(main_island, fill=LAND_FILL, outline=LAND_OUTLINE)
    d.line(main_island + [main_island[0]], fill=LAND_OUTLINE, width=3)

    # Smaller northern islands (Biak / Yapen stylized)
    for poly in [
        [(int(w * 0.34), int(h * 0.21)), (int(w * 0.41), int(h * 0.19)), (int(w * 0.43), int(h * 0.24)), (int(w * 0.36), int(h * 0.25))],
        [(int(w * 0.45), int(h * 0.26)), (int(w * 0.53), int(h * 0.25)), (int(w * 0.54), int(h * 0.28)), (int(w * 0.46), int(h * 0.29))],
    ]:
        d.polygon(poly, fill=LAND_FILL, outline=LAND_OUTLINE)

    # Top-left map caption
    f_cap, t_cap = fit_single_line(d, "PAPUA REGION · INDONESIA", "sans_bold", 17, 11, w - 36)
    d.text((18, 16), t_cap, font=f_cap, fill=INK_PRIMARY)

    # 3 translucent concentric terracotta alert ripples via true alpha compositing
    cx, cy = int(w * 0.62), int(h * 0.45)
    for r, alpha, lw in [(108, 30, 2), (72, 46, 3), (38, 72, 3)]:
        layer = alpha_overlay(
            layer,
            lambda od, r=r, alpha=alpha, lw=lw: od.ellipse(
                [cx - r, cy - r, cx + r, cy + r],
                fill=(199, 75, 50, alpha),
                outline=(199, 75, 50, min(255, alpha + 150)),
                width=lw,
            ),
        )
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=ACCENT_RED, outline=WHITE, width=2)

    # Secondary city pins with crisp placement inside the map frame
    pins = [
        (int(w * 0.72), int(h * 0.35), "Jayapura", (-6, -24)),
        (int(w * 0.44), int(h * 0.47), "Paniai", (-66, -9)),
        (int(w * 0.61), int(h * 0.56), "Wamena", (12, -8)),
    ]
    f_pin = load_font("sans_bold", 15)
    for px, py, label, (ox, oy) in pins:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=INK_PRIMARY, outline=WHITE, width=2)
        d.text((px + ox, py + oy), label, font=f_pin, fill=INK_PRIMARY)

    # Bottom-right deep forest green data block: 62 DEAD / ~70 INJURED
    stat_w = int(w * 0.48)
    stat_h = 112
    sx1, sy1, sx2, sy2 = w - stat_w - 16, h - stat_h - 16, w - 16, h - 16
    d.rectangle([sx1, sy1, sx2, sy2], fill=INK_PRIMARY)
    d.rectangle([sx1, sy1, sx1 + 6, sy2], fill=ACCENT_RED)

    f_dead, t_dead = fit_single_line(d, "62 DEAD", "serif_bold", 38, 22, stat_w - 28)
    d.text((sx1 + 20, sy1 + 16), t_dead, font=f_dead, fill=WHITE)

    f_inj, t_inj = fit_single_line(d, "~70 INJURED", "sans_bold", 20, 13, stat_w - 28)
    d.text((sx1 + 20, sy1 + 68), t_inj, font=f_inj, fill=RULE_COLOR)

    base_img.paste(layer.convert("RGB"), (x1, y1))


# ---------------------------------------------------------------------------
# Card 2 Illustration: Sarov 180-deg Upper Radiation Gauge + Industrial Wing
# ---------------------------------------------------------------------------
def draw_illus_sarov(base_img: Image.Image, box: Tuple[int, int, int, int]) -> None:
    """Upper-semicircle zero-radiation gauge (180..360 deg only) + facility."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    layer = Image.new("RGB", (w, h), ILLUS_BG)
    d = ImageDraw.Draw(layer)
    d.rectangle([0, 0, w - 1, h - 1], outline=RULE_COLOR, width=2)

    # Vertical divider between gauge (left 50%) and industrial silhouette (right 50%)
    mid_x = int(w * 0.50)
    d.line([(mid_x, 16), (mid_x, h - 16)], fill=RULE_COLOR, width=2)

    # --- LEFT: 180-deg Upper Semicircle Radiation Safety Gauge ---
    gx = mid_x // 2
    gy = int(h * 0.66)
    r_outer = min(int(mid_x * 0.39), int(h * 0.52))
    r_inner = r_outer - 16

    # Semicircle zones strictly in upper half [180, 360]
    bbox_out = [gx - r_outer, gy - r_outer, gx + r_outer, gy + r_outer]
    d.arc(bbox_out, start=180, end=255, fill=ACCENT_SAFE, width=14)
    d.arc(bbox_out, start=255, end=315, fill=ACCENT_AMBER, width=14)
    d.arc(bbox_out, start=315, end=360, fill=ACCENT_RED, width=14)

    # Base horizontal line of semicircle
    d.line([(gx - r_outer - 6, gy), (gx + r_outer + 6, gy)], fill=INK_PRIMARY, width=2)

    # Tick marks strictly in upper semicircle [180..360] (never below gy!)
    for deg in range(180, 361, 15):
        rad = math.radians(deg)
        is_major = (deg % 45 == 0)
        t_in = r_inner - (10 if is_major else 5)
        t_out = r_inner + 1
        p1 = (gx + math.cos(rad) * t_in, gy + math.sin(rad) * t_in)
        p2 = (gx + math.cos(rad) * t_out, gy + math.sin(rad) * t_out)
        d.line([p1, p2], fill=INK_PRIMARY, width=3 if is_major else 2)

    # Tapered needle strictly at left zero mark (186 deg) for unmistakable readability
    ptr_rad = math.radians(186)
    ptr_len = r_inner - 4
    px = gx + math.cos(ptr_rad) * ptr_len
    py = gy + math.sin(ptr_rad) * ptr_len
    perp_x = -math.sin(ptr_rad) * 5.0
    perp_y = math.cos(ptr_rad) * 5.0
    d.polygon(
        [(px, py), (gx + perp_x, gy + perp_y), (gx - perp_x, gy - perp_y)],
        fill=INK_PRIMARY,
    )
    d.ellipse([gx - 9, gy - 9, gx + 9, gy + 9], fill=ACCENT_SAFE, outline=INK_PRIMARY, width=2)

    # Clean readout strictly below baseline, zero overlap with any tick
    f_val, t_val = fit_single_line(d, "0.00 uSv", "sans_bold", 24, 14, mid_x - 24)
    draw_centered_text(d, gx, gy + (h - gy) * 0.52, t_val, f_val, INK_PRIMARY)

    # --- RIGHT: Non-Nuclear Industrial Wing Silhouette + NO LEAK Pill ---
    rx1, rx2 = mid_x + 22, w - 22
    rw = rx2 - rx1
    base_y = h - 54

    f_wing, t_wing = fit_single_line(d, "NON-NUCLEAR WING", "sans_bold", 14, 10, rw)
    d.text((rx1, 14), t_wing, font=f_wing, fill=MUTED_TEXT)

    # Ground line
    d.line([(rx1, base_y), (rx2, base_y)], fill=INK_PRIMARY, width=3)

    # Sawtooth industrial hall silhouette
    b_left = rx1 + int(rw * 0.06)
    b_right = rx1 + int(rw * 0.78)
    bay_w = (b_right - b_left) // 3
    roof_pts = [(b_left, base_y), (b_left, base_y - 64)]
    for i in range(3):
        bx = b_left + i * bay_w
        roof_pts.append((bx + int(bay_w * 0.72), base_y - 86))
        roof_pts.append((bx + bay_w, base_y - 64))
    roof_pts.append((b_right, base_y))
    d.polygon(roof_pts, fill=INK_SECONDARY)

    # Industrial chimney on right side
    ch_x1 = b_right + 10
    ch_x2 = min(rx2 - 8, ch_x1 + 26)
    d.polygon(
        [(ch_x1 + 4, base_y - 108), (ch_x2 - 4, base_y - 108), (ch_x2, base_y), (ch_x1, base_y)],
        fill=INK_PRIMARY,
    )

    # Small glowing windows on industrial wing
    for i in range(3):
        wx = b_left + i * bay_w + 14
        d.rectangle([wx, base_y - 44, wx + bay_w - 28, base_y - 24], fill=ILLUS_BG)

    # Green capsule badge: NO LEAK
    pill_w = min(156, rw - 16)
    pill_x1 = rx1 + (rw - pill_w) // 2
    draw_pill(
        d,
        (pill_x1, h - 42, pill_x1 + pill_w, h - 10),
        "NO LEAK",
        bg=ACCENT_SAFE,
        fg=WHITE,
        max_font=18,
        min_font=12,
    )

    base_img.paste(layer, (x1, y1))


# ---------------------------------------------------------------------------
# Card 3 Illustration: Havana Radar + 2 Interceptors + 3 Separated Leaflets
# ---------------------------------------------------------------------------
def draw_illus_cuba(base_img: Image.Image, box: Tuple[int, int, int, int]) -> None:
    """Forest-green circular radar screen, sweep sector, 2 jets, 3 leaflets."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    layer = Image.new("RGBA", (w, h), (239, 236, 227, 255))
    d = ImageDraw.Draw(layer)
    d.rectangle([0, 0, w - 1, h - 1], outline=RULE_COLOR, width=2)

    cx, cy = w // 2, int(h * 0.46)
    rad = min(w, h) // 2 - 30

    # Deep forest green radar disk
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=RADAR_BG, outline=INK_PRIMARY, width=4)

    # 45-degree translucent radar sweep wedge via true alpha compositing
    layer = alpha_overlay(
        layer,
        lambda od: od.pieslice(
            [cx - rad + 4, cy - rad + 4, cx + rad - 4, cy + rad - 4],
            start=285,
            end=330,
            fill=(62, 124, 107, 110),
        ),
    )
    d = ImageDraw.Draw(layer)

    # 3 concentric radar rings + crosshairs
    for frac in (0.33, 0.66, 0.94):
        rr = int(rad * frac)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=RADAR_LINE, width=2)
    d.line([(cx - rad + 8, cy), (cx + rad - 8, cy)], fill=RADAR_LINE, width=2)
    d.line([(cx, cy - rad + 8), (cx, cy + rad - 8)], fill=RADAR_LINE, width=2)

    # Sweep leading edge highlight + radar hub dot
    ang_lead = math.radians(330)
    d.line(
        [(cx, cy), (cx + math.cos(ang_lead) * (rad - 4), cy + math.sin(ang_lead) * (rad - 4))],
        fill=ACCENT_SAFE,
        width=3,
    )
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=ACCENT_SAFE, outline=WHITE, width=1)

    # 2 interceptor jet vector tracks (dashed trails + crisp triangular jet glyphs)
    jets = [
        ((cx - int(rad * 0.72), cy + int(rad * 0.44)), (cx - int(rad * 0.18), cy - int(rad * 0.14))),
        ((cx - int(rad * 0.52), cy + int(rad * 0.66)), (cx + int(rad * 0.06), cy + int(rad * 0.14))),
    ]
    for p_start, p_end in jets:
        draw_dashed_line(d, p_start, p_end, ACCENT_AMBER, width=3, dash=9, gap=7)
        ang = math.atan2(p_end[1] - p_start[1], p_end[0] - p_start[0])
        tip = p_end
        left = (
            tip[0] - 20 * math.cos(ang - 0.42),
            tip[1] - 20 * math.sin(ang - 0.42),
        )
        right = (
            tip[0] - 20 * math.cos(ang + 0.42),
            tip[1] - 20 * math.sin(ang + 0.42),
        )
        d.polygon([tip, left, right], fill=ACCENT_RED, outline=WHITE)

    # 3 clearly separated tilted white leaflets (strictly non-overlapping coordinates)
    leaflets = [
        (cx + int(rad * 0.36), cy - int(rad * 0.42), -18),
        (cx + int(rad * 0.56), cy - int(rad * 0.04), 16),
        (cx + int(rad * 0.24), cy + int(rad * 0.42), -12),
    ]
    lw_box, lh_box = 38, 26
    for lx, ly, tilt in leaflets:
        rad_t = math.radians(tilt)
        ct, st = math.cos(rad_t), math.sin(rad_t)
        hw, hh = lw_box / 2.0, lh_box / 2.0
        corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
        poly = [(lx + px * ct - py * st, ly + px * st + py * ct) for px, py in corners]
        d.polygon(poly, fill=WHITE, outline=ACCENT_AMBER)
        # Two tiny text lines inside each leaflet
        for row_off in (-4, 4):
            a = (lx + (-hw + 6) * ct - row_off * st, ly + (-hw + 6) * st + row_off * ct)
            b = (lx + (hw - 6) * ct - row_off * st, ly + (hw - 6) * st + row_off * ct)
            d.line([a, b], fill=INK_SECONDARY, width=2)

    # Bottom caption strip
    f_cap, t_cap = fit_single_line(d, "HAVANA AIRSPACE · SCRAMBLE", "sans_bold", 16, 11, w - 24)
    draw_centered_text(d, cx, h - 16, t_cap, f_cap, INK_PRIMARY)

    base_img.paste(layer.convert("RGB"), (x1, y1))


# ---------------------------------------------------------------------------
# Card 4 Illustration: Economist-Style Wall Street Slide Chart
# ---------------------------------------------------------------------------
def draw_illus_markets(base_img: Image.Image, box: Tuple[int, int, int, int]) -> None:
    """Economist-style plunge line chart: S&P 500 (-1%) & Nasdaq (-2%)."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    layer = Image.new("RGBA", (w, h), (239, 236, 227, 255))
    d = ImageDraw.Draw(layer)
    d.rectangle([0, 0, w - 1, h - 1], outline=RULE_COLOR, width=2)

    # Top chart title
    f_t, t_t = fit_single_line(d, "US EQUITIES · DAILY MOVE", "sans_bold", 17, 11, w - 32)
    d.text((18, 16), t_t, font=f_t, fill=INK_PRIMARY)

    # Chart plotting box with generous inner margin for Y labels & bottom legend
    px1, py1, px2, py2 = 72, 62, w - 24, h - 66
    pw = px2 - px1
    ph = py2 - py1

    # 3 horizontal dashed gridlines: 0%, -1%, -2%
    y_levels = [
        (0.10, "0%"),
        (0.50, "-1%"),
        (0.90, "-2%"),
    ]
    f_axis = load_font("sans_bold", 16)
    for frac, label in y_levels:
        gy = int(py1 + ph * frac)
        draw_dashed_line(d, (px1, gy), (px2, gy), RULE_COLOR, width=2, dash=8, gap=6)
        lw_lbl, lh_lbl = measure_text(d, label, f_axis)
        d.text((px1 - lw_lbl - 10, gy - lh_lbl // 2 - 2), label, font=f_axis, fill=MUTED_TEXT)

    # Baseline 0% accent tick
    y0 = int(py1 + ph * 0.10)
    d.line([(px1, y0), (px2, y0)], fill=INK_PRIMARY, width=2)

    # Normalized data series (values in percent: 0.0 down to -2.0)
    sp_vals = [0.00, 0.08, -0.15, -0.32, -0.28, -0.58, -0.74, -0.88, -1.02]
    nq_vals = [0.00, 0.04, -0.35, -0.68, -0.62, -1.18, -1.52, -1.78, -1.96]

    def to_pt(idx: int, val: float, total: int) -> Tuple[float, float]:
        tx = px1 + (pw * idx) / float(total - 1)
        # Map 0.0 -> 0.10, -2.0 -> 0.90
        frac = 0.10 + (-val / 2.0) * 0.80
        ty = py1 + ph * frac
        return (tx, ty)

    sp_pts = [to_pt(i, v, len(sp_vals)) for i, v in enumerate(sp_vals)]
    nq_pts = [to_pt(i, v, len(nq_vals)) for i, v in enumerate(nq_vals)]

    # Soft terracotta area fill under Nasdaq curve via true alpha compositing
    fill_poly = [(px1, y0)] + nq_pts + [(px2, y0)]
    layer = alpha_overlay(
        layer,
        lambda od: od.polygon(fill_poly, fill=(199, 75, 50, 44)),
    )
    d = ImageDraw.Draw(layer)

    # Re-draw dashed reference lines subtly over the wash for crisp readability
    for frac, _ in y_levels[1:]:
        gy = int(py1 + ph * frac)
        draw_dashed_line(d, (px1, gy), (px2, gy), ILLUS_GRID, width=2, dash=8, gap=6)

    # S&P 500 line (slate blue)
    d.line(sp_pts, fill=INK_SECONDARY, width=5, joint="curve")
    sx_end, sy_end = sp_pts[-1]
    d.ellipse([sx_end - 6, sy_end - 6, sx_end + 6, sy_end + 6], fill=INK_SECONDARY, outline=WHITE, width=2)

    # Nasdaq bold line (terracotta)
    d.line(nq_pts, fill=ACCENT_RED, width=7, joint="curve")
    nx_end, ny_end = nq_pts[-1]
    d.ellipse([nx_end - 7, ny_end - 7, nx_end + 7, ny_end + 7], fill=ACCENT_RED, outline=WHITE, width=2)

    # Bottom legend: "S&P 500 -1%" and "Nasdaq -2%" with >= 18px guaranteed gap
    leg_y = h - 38
    leg_w = (w - 36) // 2 - 12
    f_l1, t_l1 = fit_single_line(d, "S&P 500 -1%", "sans_bold", 18, 11, leg_w - 22)
    f_l2, t_l2 = fit_single_line(d, "Nasdaq -2%", "sans_bold", 18, 11, leg_w - 22)
    w1, h1 = measure_text(d, t_l1, f_l1)
    w2, h2 = measure_text(d, t_l2, f_l2)

    gap = 22
    sw = 14
    total_leg_w = (sw + 8 + w1) + gap + (sw + 8 + w2)
    start_x = max(14, (w - total_leg_w) // 2)

    # Item 1: S&P 500
    d.rectangle([start_x, leg_y + 4, start_x + sw, leg_y + 4 + sw], fill=INK_SECONDARY)
    d.text((start_x + sw + 8, leg_y + (sw - h1) // 2 + 2), t_l1, font=f_l1, fill=INK_SECONDARY)

    # Item 2: Nasdaq
    x_item2 = start_x + sw + 8 + w1 + gap
    d.rectangle([x_item2, leg_y + 4, x_item2 + sw, leg_y + 4 + sw], fill=ACCENT_RED)
    d.text((x_item2 + sw + 8, leg_y + (sw - h2) // 2 + 2), t_l2, font=f_l2, fill=ACCENT_RED)

    base_img.paste(layer.convert("RGB"), (x1, y1))


# ---------------------------------------------------------------------------
# Card 5 Illustration: Dual-Zone Tactical (Hormuz Rescue + Missile Intercept)
# ---------------------------------------------------------------------------
def draw_illus_mideast(base_img: Image.Image, box: Tuple[int, int, int, int]) -> None:
    """Top: Strait rescue beacon + PILOT RESCUED; Bottom: Missile intercept."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    layer = Image.new("RGB", (w, h), CARD_BG)
    d = ImageDraw.Draw(layer)

    gap = 16
    top_h = (h - gap) // 2
    bot_y = top_h + gap
    bot_h = h - bot_y

    # --- TOP ZONE: Strait of Hormuz Water Waves + Rescue Beacon ---
    d.rectangle([0, 0, w - 1, top_h - 1], fill=SEA_DARK, outline=INK_PRIMARY, width=2)

    f_strait, t_strait = fit_single_line(d, "STRAIT OF HORMUZ", "sans_bold", 15, 10, w - 32)
    d.text((16, 12), t_strait, font=f_strait, fill=RULE_COLOR)

    # Sinusoidal sea wave lines
    for row in range(3):
        wy_base = int(top_h * (0.34 + row * 0.18))
        pts = []
        for wx in range(10, w - 10, 8):
            wy = wy_base + math.sin(wx * 0.045 + row * 1.4) * 6.0
            pts.append((wx, wy))
        d.line(pts, fill=SEA_WAVE, width=3)

    # Concentric rescue beacon circles
    bx, by = w // 2, int(top_h * 0.48)
    for r, col, lw in [(54, ACCENT_SAFE, 2), (34, ACCENT_AMBER, 3), (16, ACCENT_RED, 3)]:
        d.ellipse([bx - r, by - r, bx + r, by + r], outline=col, width=lw)
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=WHITE)

    # PILOT RESCUED capsule
    pill_w = min(210, w - 36)
    px1 = (w - pill_w) // 2
    draw_pill(
        d,
        (px1, top_h - 46, px1 + pill_w, top_h - 12),
        "PILOT RESCUED",
        bg=ACCENT_SAFE,
        fg=WHITE,
        max_font=17,
        min_font=11,
    )

    # --- BOTTOM ZONE: Missile Parabolic Trajectory Intercepted by Defense Arc ---
    d.rectangle([0, bot_y, w - 1, h - 1], fill=ILLUS_BG, outline=RULE_COLOR, width=2)

    # Subtle tactical grid
    for gx in range(44, w - 20, 56):
        draw_dashed_line(d, (gx, bot_y + 10), (gx, h - 10), ILLUS_GRID, width=1, dash=6, gap=6)

    # Parabolic terracotta missile trajectory from bottom-left to intercept point
    ix, iy = int(w * 0.60), bot_y + int(bot_h * 0.36)
    m_pts = []
    steps = 20
    sx, sy = 26, h - 28
    for i in range(steps + 1):
        t = i / float(steps)
        mx = sx + (ix - sx) * t
        # Parabolic arch
        my = sy + (iy - sy) * t - math.sin(t * math.pi) * 48.0
        m_pts.append((mx, my))
    d.line(m_pts, fill=ACCENT_RED, width=5, joint="curve")

    # Deep forest green air-defense intercept arc rising from bottom-right
    dx0, dy0 = w - 30, h - 22
    def_pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        ax = dx0 + (ix - dx0) * t
        ay = dy0 + (iy - dy0) * t - math.sin(t * math.pi) * 24.0
        def_pts.append((ax, ay))
    d.line(def_pts, fill=INK_PRIMARY, width=5, joint="curve")

    # Defense radar dome icon at bottom-right
    d.pieslice([dx0 - 18, dy0 - 18, dx0 + 18, dy0 + 18], start=180, end=360, fill=INK_PRIMARY)

    # 8-pointed star intercept burst at (ix, iy)
    draw_star(d, ix, iy, r_outer=26, r_inner=11, points=8, fill=ACCENT_AMBER, outline=ACCENT_RED, width=2)
    draw_star(d, ix, iy, r_outer=11, r_inner=5, points=8, fill=WHITE)

    # Label top-left & crisp intercept caption
    f_lbl, t_lbl = fit_single_line(d, "RIYADH AIR DEFENSE", "sans_bold", 15, 11, w - 32)
    d.text((16, bot_y + 12), t_lbl, font=f_lbl, fill=INK_PRIMARY)
    f_int, t_int = fit_single_line(d, "INTERCEPTED", "sans_bold", 13, 10, w - ix - 26)
    d.text((ix + 24, iy - 30), t_int, font=f_int, fill=ACCENT_RED)

    base_img.paste(layer, (x1, y1))


# ---------------------------------------------------------------------------
# Card 6 Illustration: G20 Miami Seal (Skip Badge) + Gaza Flood Waves
# ---------------------------------------------------------------------------
def draw_illus_diplomacy(base_img: Image.Image, box: Tuple[int, int, int, int]) -> None:
    """Top: G20 Miami double-ring seal + terracotta slash badge; Bottom: Floods."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    layer = Image.new("RGB", (w, h), CARD_BG)
    d = ImageDraw.Draw(layer)

    gap = 16
    top_h = int((h - gap) * 0.56)
    bot_y = top_h + gap
    bot_h = h - bot_y

    # --- TOP ZONE: G20 Miami Double-Ring Seal ---
    d.rectangle([0, 0, w - 1, top_h - 1], fill=ILLUS_BG, outline=RULE_COLOR, width=2)

    cx, cy = w // 2, top_h // 2
    r_out = min(w, top_h) // 2 - 18
    r_in = r_out - 12

    # Forest green double ring
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=CARD_BG, outline=INK_PRIMARY, width=5)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=INK_PRIMARY, width=2)

    # Centered 3-line stamp text strictly constrained inside inner ring
    inner_w = int(r_in * 1.48)
    f_g20, t_g20 = fit_single_line(d, "G20", "serif_bold", 40, 20, inner_w)
    f_mia, t_mia = fit_single_line(d, "MIAMI", "sans_bold", 20, 12, inner_w)
    f_dt, t_dt = fit_single_line(d, "DEC 14-15", "sans_bold", 15, 10, inner_w)

    draw_centered_text(d, cx, cy - r_in * 0.30, t_g20, f_g20, INK_PRIMARY)
    draw_centered_text(d, cx, cy + r_in * 0.14, t_mia, f_mia, INK_SECONDARY)
    draw_centered_text(d, cx, cy + r_in * 0.46, t_dt, f_dt, MUTED_TEXT)

    # Top-right terracotta prohibition / skip slash circle badge
    br = 26
    bx = cx + int(r_out * 0.72)
    by = cy - int(r_out * 0.68)
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=CARD_BG, outline=ACCENT_RED, width=6)
    off = int(br * 0.68)
    d.line([(bx - off, by - off), (bx + off, by + off)], fill=ACCENT_RED, width=6)

    # --- BOTTOM ZONE: 3-Layer Sinusoidal Flood Waves + UN ALERT ---
    d.rectangle([0, bot_y, w - 1, h - 1], fill=ILLUS_BG_ALT, outline=RULE_COLOR, width=2)

    # 3 filled sinusoidal flood wave layers (back to front)
    wave_specs = [
        (0.40, 10.0, 0.040, 0.0, WAVE_3),
        (0.56, 12.0, 0.048, 1.5, WAVE_2),
        (0.72, 11.0, 0.055, 3.0, WAVE_1),
    ]
    for y_frac, amp, freq, phase, col in wave_specs:
        base_wy = bot_y + int(bot_h * y_frac)
        poly = [(2, h - 2)]
        for wx in range(2, w - 1, 6):
            wy = base_wy + math.sin(wx * freq + phase) * amp
            poly.append((wx, wy))
        poly.append((w - 2, h - 2))
        d.polygon(poly, fill=col)

    # UN ALERT pill positioned cleanly in upper area of bottom zone
    pill_w = min(168, w - 40)
    px1 = (w - pill_w) // 2
    draw_pill(
        d,
        (px1, bot_y + 14, px1 + pill_w, bot_y + 48),
        "UN ALERT",
        bg=ACCENT_RED,
        fg=WHITE,
        max_font=18,
        min_font=12,
    )

    base_img.paste(layer, (x1, y1))


# ---------------------------------------------------------------------------
# Card Builders (Exact 2048x2048 Swiss Grid Coordinates)
# ---------------------------------------------------------------------------
def draw_card_1(img: Image.Image, draw: ImageDraw.ImageDraw) -> None:
    """Card 1 (Lead 60%): (64, 272, 1264, 822), text left + Papua map right."""
    box = (64, 272, 1264, 822)
    draw_card_frame(draw, box, ACCENT_RED, top_bar_h=6)

    pad_x, pad_top, pad_bot = 32, 30, 26
    x1, y1, x2, y2 = box
    inner_w = (x2 - x1) - pad_x * 2
    text_w = int(inner_w * 0.52)
    gap = 28

    text_box = (x1 + pad_x, y1 + pad_top, x1 + pad_x + text_w, y2 - pad_bot)
    draw_card_copy(
        draw,
        text_box,
        DISPATCHES[0],
        headline_max=44,
        headline_min=24,
        body_max=25,
        body_min=16,
        headline_max_lines=4,
    )

    illus_box = (x1 + pad_x + text_w + gap, y1 + pad_top, x2 - pad_x, y2 - pad_bot)
    draw_illus_papua(img, illus_box)


def draw_card_2(img: Image.Image, draw: ImageDraw.ImageDraw) -> None:
    """Card 2 (40%): (1288, 272, 1984, 822), top illustration (~182px) + copy below."""
    box = (1288, 272, 1984, 822)
    draw_card_frame(draw, box, INK_PRIMARY, top_bar_h=6)

    pad_x, pad_top, pad_bot = 28, 24, 22
    x1, y1, x2, y2 = box

    illus_h = 182
    illus_box = (x1 + pad_x, y1 + pad_top, x2 - pad_x, y1 + pad_top + illus_h)
    draw_illus_sarov(img, illus_box)

    text_box = (x1 + pad_x, y1 + pad_top + illus_h + 18, x2 - pad_x, y2 - pad_bot)
    draw_card_copy(
        draw,
        text_box,
        DISPATCHES[1],
        headline_max=32,
        headline_min=20,
        body_max=23,
        body_min=16,
        headline_max_lines=3,
    )


def draw_side_by_side_card(
    img: Image.Image,
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    item: Dict[str, str],
    illus_fn,
    text_ratio: float = 0.54,
) -> None:
    """Generic left-copy / right-diagram card for Cards 3, 4, 5, 6."""
    draw_card_frame(draw, box, item["accent"], top_bar_h=5)

    pad_x, pad_top, pad_bot = 28, 26, 24
    x1, y1, x2, y2 = box
    inner_w = (x2 - x1) - pad_x * 2
    gap = 24
    text_w = int((inner_w - gap) * text_ratio)

    text_box = (x1 + pad_x, y1 + pad_top, x1 + pad_x + text_w, y2 - pad_bot)
    draw_card_copy(
        draw,
        text_box,
        item,
        headline_max=36,
        headline_min=21,
        body_max=24,
        body_min=16,
        headline_max_lines=4,
    )

    illus_box = (x1 + pad_x + text_w + gap, y1 + pad_top, x2 - pad_x, y2 - pad_bot)
    illus_fn(img, illus_box)


# ---------------------------------------------------------------------------
# Main Render Pipeline
# ---------------------------------------------------------------------------
def render_infographic(output_path: str) -> None:
    """Render the full 2048x2048 canvas and downsample to 1024x1024 RGB PNG."""
    img = Image.new("RGB", (W, H), BG_PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead
    draw_masthead(draw)

    # Row 1: 60% Lead + 40% Secondary
    draw_card_1(img, draw)
    draw_card_2(img, draw)

    # Row 2: 50% + 50%
    draw_side_by_side_card(img, draw, (64, 846, 1012, 1396), DISPATCHES[2], draw_illus_cuba, text_ratio=0.53)
    draw_side_by_side_card(img, draw, (1036, 846, 1984, 1396), DISPATCHES[3], draw_illus_markets, text_ratio=0.52)

    # Row 3: 50% + 50%
    draw_side_by_side_card(img, draw, (64, 1420, 1012, 1950), DISPATCHES[4], draw_illus_mideast, text_ratio=0.54)
    draw_side_by_side_card(img, draw, (1036, 1420, 1984, 1950), DISPATCHES[5], draw_illus_diplomacy, text_ratio=0.54)

    # Footer
    draw_footer(draw)

    # High-quality 2x downsample to 1024x1024 RGB PNG (no metadata chunks)
    final_img = img.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS).convert("RGB")
    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    final_img.save(output_path, format="PNG", optimize=True)


def resolve_default_output() -> str:
    """Use /output/entry.png inside writable sandbox containers, else entry.png."""
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.png"
    return "entry.png"


def copy_bundled_entry(src: Path, output_path: str) -> None:
    """Byte-for-byte copy of bundled entry.png using Python stdlib only."""
    dst = Path(output_path)
    out_dir = dst.resolve().parent
    if str(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    if src.resolve() == dst.resolve():
        return
    shutil.copyfile(str(src), str(dst))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the December 5, 2026 World in Brief 1024x1024 PNG."
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output PNG file path (default: /output/entry.png if writable, else entry.png)",
    )
    parser.add_argument(
        "--render",
        action="store_true",
        help="Force live 2x supersampled rendering via Pillow instead of copying bundled entry.png",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = args.output if args.output else resolve_default_output()
    bundled_entry = Path(__file__).resolve().parent / "entry.png"

    if args.render or not bundled_entry.is_file():
        if Image is None:
            raise RuntimeError(
                "Pillow is not installed and bundled entry.png is missing; "
                "install Pillow>=10.0.0 to render from scratch."
            )
        render_infographic(output_path)
        return

    copy_bundled_entry(bundled_entry, output_path)


if __name__ == "__main__":
    main()
