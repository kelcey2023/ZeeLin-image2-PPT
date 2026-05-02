"""
Design system for the 深度研究报告 (Deep Research Report) template.

Aesthetic: "Midnight Executive" — navy + ice blue, with sharp red accents for emphasis.
Inspired by McKinsey/BCG report aesthetics, but tuned for AI-generated research output.

All measurements in EMU-friendly units: inches for positions, points for fonts.
Colors as hex strings (no #), python-pptx RGBColor takes hex.

Edit this file (or pass a custom Style) to rebrand without touching layout code.
"""
from __future__ import annotations

from dataclasses import dataclass
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor


# ----------------------------- Color tokens --------------------------------


@dataclass(frozen=True)
class Palette:
    """A research-report palette. Use one dominant color + accents."""

    primary: str        # Dominant. Used for title page bg, headers, emphasis.
    primary_dark: str   # Darker shade, for section dividers / executive summary.
    secondary: str      # Light/cool tone for content backgrounds, surfaces.
    accent: str         # Sharp callout color (use sparingly).
    text_dark: str      # Body text on light bg.
    text_light: str     # Body text on dark bg (off-white, never pure white).
    text_muted: str     # Secondary/caption text.
    surface: str        # Default slide background.
    rule: str           # Subtle divider lines.

    def rgb(self, name: str) -> RGBColor:
        hex_str = getattr(self, name)
        return RGBColor.from_string(hex_str)


# Default palette — Midnight Executive
MIDNIGHT_EXECUTIVE = Palette(
    primary="1E2761",
    primary_dark="0E163F",
    secondary="CADCFC",
    accent="C8102E",       # Sharp crimson — used for "key insight" callouts only
    text_dark="1A1A1A",
    text_light="F5F5F5",
    text_muted="6B6B6B",
    surface="FFFFFF",
    rule="D8D8D8",
)


# Alternative palettes (can be selected via config)
CHARCOAL_MINIMAL = Palette(
    primary="2C2C2C",
    primary_dark="1A1A1A",
    secondary="ECECEC",
    accent="E63946",
    text_dark="1A1A1A",
    text_light="F5F5F5",
    text_muted="757575",
    surface="FFFFFF",
    rule="DDDDDD",
)

OCEAN_DEPTH = Palette(
    primary="065A82",
    primary_dark="03334A",
    secondary="C9E4F1",
    accent="F77F00",
    text_dark="1A1A1A",
    text_light="F5F5F5",
    text_muted="6B6B6B",
    surface="FFFFFF",
    rule="D8D8D8",
)

PALETTES = {
    "midnight": MIDNIGHT_EXECUTIVE,
    "charcoal": CHARCOAL_MINIMAL,
    "ocean": OCEAN_DEPTH,
}


# ----------------------------- Typography ---------------------------------


@dataclass(frozen=True)
class FontStack:
    """Font fallback chain. python-pptx applies the first; the rest are
    documented for clarity. Cross-platform CJK requires explicit eastAsia run prop."""

    latin: str          # English / digit / punctuation
    cjk: str            # Chinese / Japanese / Korean
    monospace: str      # Code blocks


# Source Han fonts are common on modern systems (macOS, Linux, Windows w/ Office 365).
# Fallback is handled by the OS when the named font is missing.
SERIF = FontStack(
    latin="Georgia",
    cjk="Source Han Serif SC",   # Falls back to Songti SC / 宋体 on systems without
    monospace="Consolas",
)

SANS = FontStack(
    latin="Calibri",
    cjk="Source Han Sans SC",    # Falls back to PingFang SC / 微软雅黑
    monospace="Consolas",
)


@dataclass(frozen=True)
class Type:
    """Font sizes and weights for each content role. Sizes in points."""

    title: int = 44             # Cover title
    subtitle: int = 22          # Cover subtitle
    section_header: int = 36    # Section divider heading
    slide_title: int = 28       # Per-slide title
    h2: int = 20                # Subsection within slide
    body: int = 16              # Default body text
    body_small: int = 13        # Compact body / dense text
    caption: int = 11           # Captions, footnotes, source citations
    stat_big: int = 64          # Large stat numbers
    stat_label: int = 14        # Stat labels under big numbers
    quote: int = 22             # Pull-quote on insight pages


# ----------------------------- Layout tokens ------------------------------


@dataclass(frozen=True)
class Layout:
    """Layout tokens: margins, gaps, slide dimensions."""

    slide_width: float = 13.333         # inches (16:9)
    slide_height: float = 7.5

    margin_left: float = 0.6
    margin_right: float = 0.6
    margin_top: float = 0.5
    margin_bottom: float = 0.5

    gap_small: float = 0.2
    gap_medium: float = 0.4
    gap_large: float = 0.7

    title_height: float = 0.85          # Per-slide title height
    footer_height: float = 0.35         # Page number / source footer

    @property
    def content_width(self) -> float:
        return self.slide_width - self.margin_left - self.margin_right

    @property
    def content_height(self) -> float:
        return self.slide_height - self.margin_top - self.margin_bottom

    @property
    def body_top(self) -> float:
        """Y position where body content starts (below title)."""
        return self.margin_top + self.title_height + self.gap_small


# ----------------------------- Public Style class -------------------------


@dataclass
class Style:
    """A complete style configuration. Pass to template.build() to override defaults."""

    palette: Palette = MIDNIGHT_EXECUTIVE
    serif: FontStack = SERIF
    sans: FontStack = SANS
    type: Type = Type()
    layout: Layout = Layout()


DEFAULT_STYLE = Style()
