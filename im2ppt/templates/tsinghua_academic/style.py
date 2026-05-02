"""
Tsinghua Academic style — for 学术汇报 / 产业宣讲 / 政企汇报 PPT.

Per Aggah's spec:
- 白色为底色, 黑/蓝/红 三色字 (black body, blue accent, red for core laws)
- 标题黑色, 重要文字蓝色, 核心定律红色
- 微软雅黑 / 思源黑体, 无衬线
- Cover 44pt / Chapter 36pt / Slide title 28pt / Body 18pt / Footer 12pt / Golden quote 32pt
- 留白充足, 模块化, 一页一个核心观点
- 无装饰: 不加标题下划线, 不加彩色装饰条, 不加米色背景
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pptx.util import Pt


@dataclass(frozen=True)
class Palette:
    primary: str          # 黑 — used for titles, body
    primary_dark: str     # 同 primary
    secondary: str        # 蓝 — important text, accents
    accent: str           # 红 — core laws / golden quotes
    text_dark: str        # 黑
    text_light: str       # 白 (用于反白页, 仅章节扉页可选)
    text_muted: str       # 灰 — footer
    surface: str          # 白
    rule: str             # 浅灰 — subtle dividers


# 沈阳团队学术风格调色板
TSINGHUA = Palette(
    primary="000000",       # 标题黑
    primary_dark="000000",
    secondary="1E40AF",     # 重要内容蓝 (Tsinghua Blue 偏深, 也接近 ICONIC PRESSGE 蓝)
    accent="C8102E",        # 核心定律红
    text_dark="1A1A1A",     # 正文黑
    text_light="FFFFFF",
    text_muted="6B7280",    # 页脚灰
    surface="FFFFFF",       # 白底
    rule="D1D5DB",          # 极淡灰 - 用于必要的分割
)


@dataclass(frozen=True)
class FontStack:
    latin: str
    cjk: str
    monospace: str


# 微软雅黑 / 思源黑体 — 严格按用户规范
SANS = FontStack(
    latin="Calibri",
    cjk="Microsoft YaHei",  # fallback chain handled by OS: 微软雅黑 → 思源黑体 → 等线
    monospace="Consolas",
)

# 标题不用衬线字体 — 用户明确要求黑体
SERIF = FontStack(
    latin="Calibri",
    cjk="Microsoft YaHei",
    monospace="Consolas",
)


@dataclass(frozen=True)
class Type:
    """Font sizes per user spec — all in points.

    Unified hierarchy (top → bottom):
      cover_title (44pt)    → only on cover
      chapter_title (36pt)  → only on chapter dividers (no image)
      chapter_title_img (28pt) → chapter dividers WITH image (smaller for fit)
      concept_title (40pt)  → original concept hero pages
      slide_title (28pt)    → ALL standard content slide titles (consistent!)
      h2 (22pt)             → secondary headings within a slide
      body (18pt)           → body text
      body_small (15pt)     → dense body / table content
      caption (12pt)        → footers, page numbers
      stat_big (72pt)       → dashboard numbers
      stat_label (14pt)     → labels under stat numbers
      quote (28pt)          → golden quotes
    """
    cover_title: int = 44
    cover_subtitle: int = 22
    chapter_title: int = 36
    chapter_title_img: int = 28      # When image is present on chapter divider
    chapter_number: int = 100
    concept_title: int = 40           # Was 56 — toned down for elegance
    slide_title: int = 28             # Universal content-slide title size
    h2: int = 22
    body: int = 18
    body_small: int = 15
    caption: int = 12
    stat_big: int = 72                # Was 80 — slightly smaller for balance
    stat_label: int = 14
    quote: int = 28                   # Was 30 — consistent with slide_title
    formula: int = 22                 # The blue formula box on concept pages


@dataclass(frozen=True)
class Layout:
    slide_width: float = 13.333
    slide_height: float = 7.5
    margin_left: float = 0.7
    margin_right: float = 0.7
    margin_top: float = 0.55
    margin_bottom: float = 0.5
    gap_small: float = 0.2
    gap_medium: float = 0.4
    gap_large: float = 0.7
    title_height: float = 0.85
    footer_height: float = 0.35

    @property
    def content_width(self) -> float:
        return self.slide_width - self.margin_left - self.margin_right

    @property
    def content_height(self) -> float:
        return self.slide_height - self.margin_top - self.margin_bottom

    @property
    def body_top(self) -> float:
        return self.margin_top + self.title_height + self.gap_small


@dataclass
class Style:
    palette: Palette = TSINGHUA
    serif: FontStack = SERIF
    sans: FontStack = SANS
    type: Type = Type()
    layout: Layout = Layout()
    footer_attribution: str = "清华大学 · 新媒沈阳团队"
    footer_date: str = "2026 年 4 月"


DEFAULT_STYLE = Style()
