"""
Layout renderers for deep_research_report.

Each `render_*` function takes a (Presentation, SlideSpec, Style) triple and
adds one slide to the presentation using python-pptx primitives only.

Design principles (per pptx skill guidance):
  - Strong color dominance (one primary, used 60-70%)
  - Dark/light contrast (cover + section dividers dark, content light)
  - No "AI slop" markers: no accent line under titles, no full-width colored bars,
    no cream backgrounds
  - Every slide has a visual element (number, icon-ish circle, contrast block)
  - 0.5"+ margins, breathing room
  - Strong type contrast (28pt titles vs 14-16pt body)
"""
from __future__ import annotations

from typing import List

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt, Emu
from lxml import etree

from im2ppt.parsers.markdown import Block, BlockType
from im2ppt.templates.deep_research_report.schema import LayoutKind, SlideSpec
from im2ppt.templates.deep_research_report.style import Style


# ----------------------------- Helpers ------------------------------------


def _set_cjk_font(run, font_name: str) -> None:
    """Apply East Asian font name to a run (python-pptx doesn't expose this)."""
    rPr = run._r.get_or_add_rPr()
    # Remove existing ea element if any
    for ea in rPr.findall(qn("a:ea")):
        rPr.remove(ea)
    ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", font_name)


def _add_run(paragraph, text: str, *, font_name: str, cjk_font: str,
             size: int, bold: bool = False, color_hex: str = "1A1A1A",
             italic: bool = False) -> None:
    run = paragraph.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color_hex)
    _set_cjk_font(run, cjk_font)


# Markdown inline emphasis: **bold**, *italic*, `code`. We tokenize and
# render each segment as a separate run with appropriate formatting.
import re as _re

_INLINE_RE = _re.compile(
    r"(\*\*[^*\n]+?\*\*"     # **bold**
    r"|\*[^*\n]+?\*"          # *italic*
    r"|`[^`\n]+?`"            # `code`
    r")"
)


def _add_inline(paragraph, text: str, *, font_name: str, cjk_font: str,
                size: int, color_hex: str = "1A1A1A",
                base_bold: bool = False, base_italic: bool = False,
                emphasis_color: str = None) -> None:
    """Render a markdown-inline-formatted string as a sequence of runs.

    Handles **bold**, *italic*, `code` markers. Bold runs use emphasis_color
    (or fall back to color_hex). Italic runs are visually italic.
    Code runs use the monospace font (passed via font_name override is omitted
    for simplicity — kept on serif/sans for v0.1).
    """
    if not text:
        return
    parts = _INLINE_RE.split(text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            inner = part[2:-2]
            _add_run(
                paragraph, inner,
                font_name=font_name, cjk_font=cjk_font, size=size,
                bold=True, italic=base_italic,
                color_hex=emphasis_color or color_hex,
            )
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            inner = part[1:-1]
            _add_run(
                paragraph, inner,
                font_name=font_name, cjk_font=cjk_font, size=size,
                bold=base_bold, italic=True,
                color_hex=color_hex,
            )
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            inner = part[1:-1]
            _add_run(
                paragraph, inner,
                font_name=font_name, cjk_font=cjk_font, size=size,
                bold=base_bold, italic=base_italic,
                color_hex=color_hex,
            )
        else:
            _add_run(
                paragraph, part,
                font_name=font_name, cjk_font=cjk_font, size=size,
                bold=base_bold, italic=base_italic,
                color_hex=color_hex,
            )


def _strip_inline_markdown(text: str) -> str:
    """Remove inline markdown markers, leaving plain text. Used in places
    where rich runs aren't supported (table cells, badges)."""
    if not text:
        return text
    text = _re.sub(r"\*\*([^*\n]+?)\*\*", r"\1", text)
    text = _re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"\1", text)
    text = _re.sub(r"`([^`\n]+?)`", r"\1", text)
    return text


def _add_textbox(slide, *, left: float, top: float, width: float, height: float,
                 fill: str = None, line: str = None, line_width: float = 0.0):
    """Add a positioned textbox shape. Returns (shape, text_frame)."""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor.from_string(fill)
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = RGBColor.from_string(line)
        shape.line.width = Pt(line_width)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.1)
    tf.margin_right = Inches(0.1)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    # Clear default empty paragraph text
    tf.text = ""
    return shape, tf


def _set_slide_bg(slide, color_hex: str) -> None:
    """Solid fill the slide background."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor.from_string(color_hex)


def _add_page_footer(slide, spec: SlideSpec, style: Style) -> None:
    """Subtle page number + small attribution in bottom-right."""
    L = style.layout
    box, tf = _add_textbox(
        slide,
        left=L.slide_width - 1.5,
        top=L.slide_height - L.footer_height - 0.05,
        width=1.4,
        height=L.footer_height,
        fill=None,
    )
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    _add_run(
        p, f"{spec.page_number:02d}",
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=style.type.caption, color_hex=style.palette.text_muted,
    )


def _add_slide_title(slide, title: str, style: Style, *, subtitle: str = "") -> None:
    """Standard per-slide title at top-left. NO accent line below it (AI slop)."""
    L = style.layout
    # Title
    box, tf = _add_textbox(
        slide,
        left=L.margin_left,
        top=L.margin_top,
        width=L.content_width,
        height=L.title_height,
        fill=None,
    )
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    _add_run(
        p, title,
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=style.type.slide_title, bold=True, color_hex=style.palette.primary,
    )
    # Optional subtitle (e.g., parent section breadcrumb)
    if subtitle:
        box2, tf2 = _add_textbox(
            slide,
            left=L.margin_left,
            top=L.margin_top + L.title_height - 0.05,
            width=L.content_width,
            height=0.3,
            fill=None,
        )
        p2 = tf2.paragraphs[0]
        p2.alignment = PP_ALIGN.LEFT
        _add_run(
            p2, subtitle,
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.caption, color_hex=style.palette.text_muted,
            italic=True,
        )


# ----------------------------- COVER --------------------------------------


def render_cover(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.primary_dark)

    # Decorative motif: a single tall thin block on the left side, accent color
    # (commits to a visual motif per pptx skill guidance, repeated on dividers/conclusion)
    accent_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.1),
        Inches(0.08), Inches(2.8),
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = RGBColor.from_string(P.accent)
    accent_bar.line.fill.background()

    # Section breadcrumb / report kind label
    box, tf = _add_textbox(
        slide, left=0.85, top=1.05, width=L.slide_width - 1.7, height=0.4, fill=None,
    )
    p = tf.paragraphs[0]
    _add_run(
        p, "DEEP RESEARCH REPORT  ·  深度研究报告",
        font_name=style.sans.latin, cjk_font=style.sans.cjk,
        size=style.type.caption, bold=True, color_hex=P.secondary,
    )

    # Title (large)
    title_box, title_tf = _add_textbox(
        slide,
        left=0.85, top=1.7, width=L.slide_width - 1.7, height=2.5,
        fill=None,
    )
    title_tf.word_wrap = True
    p_title = title_tf.paragraphs[0]
    p_title.alignment = PP_ALIGN.LEFT
    _add_run(
        p_title, spec.title,
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=style.type.title, bold=True, color_hex=P.text_light,
    )

    # Subtitle
    if spec.subtitle:
        sub_box, sub_tf = _add_textbox(
            slide,
            left=0.85, top=4.4, width=L.slide_width - 1.7, height=1.0,
            fill=None,
        )
        p_sub = sub_tf.paragraphs[0]
        p_sub.alignment = PP_ALIGN.LEFT
        _add_run(
            p_sub, spec.subtitle,
            font_name=style.serif.latin, cjk_font=style.serif.cjk,
            size=style.type.subtitle, italic=True, color_hex=P.secondary,
        )

    # Author + date at bottom
    meta_parts = []
    if spec.data.get("author"):
        meta_parts.append(spec.data["author"])
    if spec.data.get("date"):
        meta_parts.append(spec.data["date"])
    meta_text = "  ·  ".join(meta_parts)
    if meta_text:
        meta_box, meta_tf = _add_textbox(
            slide,
            left=0.85, top=L.slide_height - 0.8, width=L.slide_width - 1.7, height=0.4,
            fill=None,
        )
        p_meta = meta_tf.paragraphs[0]
        p_meta.alignment = PP_ALIGN.LEFT
        _add_run(
            p_meta, meta_text,
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.body_small, color_hex=P.secondary,
        )

    # Tool attribution
    attr_box, attr_tf = _add_textbox(
        slide,
        left=L.slide_width - 2.5, top=L.slide_height - 0.5, width=2.3, height=0.35,
        fill=None,
    )
    p_attr = attr_tf.paragraphs[0]
    p_attr.alignment = PP_ALIGN.RIGHT
    _add_run(
        p_attr, "Generated with ZeeLin image2 PPT",
        font_name=style.sans.latin, cjk_font=style.sans.cjk,
        size=style.type.caption, color_hex=P.text_muted,
    )


# ----------------------------- EXECUTIVE SUMMARY --------------------------


def render_executive_summary(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.surface)

    _add_slide_title(slide, spec.title or "核心要点", style)

    takeaways = spec.data.get("takeaways", [])[:4]
    if not takeaways:
        return

    # 2x2 grid of takeaway cards
    n = len(takeaways)
    if n <= 2:
        cols = n
        rows = 1
    else:
        cols = 2
        rows = (n + 1) // 2

    gap = L.gap_medium
    card_width = (L.content_width - gap * (cols - 1)) / cols
    available_height = L.content_height - L.title_height - L.gap_small - L.footer_height
    card_height = (available_height - gap * (rows - 1)) / rows

    for i, item in enumerate(takeaways):
        row = i // cols
        col = i % cols
        left = L.margin_left + col * (card_width + gap)
        top = L.body_top + row * (card_height + gap)

        # Card with subtle fill
        card_shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left), Inches(top), Inches(card_width), Inches(card_height),
        )
        card_shape.fill.solid()
        card_shape.fill.fore_color.rgb = RGBColor.from_string(P.secondary)
        card_shape.line.fill.background()
        # python-pptx exposes adjustments[0] for rounded rect corner radius
        card_shape.adjustments[0] = 0.06

        # Big number badge (top-left of card)
        badge = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(left + 0.25), Inches(top + 0.25),
            Inches(0.55), Inches(0.55),
        )
        badge.fill.solid()
        badge.fill.fore_color.rgb = RGBColor.from_string(P.primary)
        badge.line.fill.background()
        badge_tf = badge.text_frame
        badge_tf.margin_left = Inches(0)
        badge_tf.margin_right = Inches(0)
        badge_tf.margin_top = Inches(0)
        badge_tf.margin_bottom = Inches(0)
        badge_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        badge_tf.text = ""
        bp = badge_tf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        _add_run(
            bp, str(i + 1),
            font_name=style.serif.latin, cjk_font=style.serif.cjk,
            size=18, bold=True, color_hex=P.text_light,
        )

        # Heading + body in card body
        text_left = left + 0.95
        text_top = top + 0.25
        text_width = card_width - 1.1
        text_height = card_height - 0.5

        body_box, body_tf = _add_textbox(
            slide,
            left=text_left, top=text_top, width=text_width, height=text_height,
            fill=None,
        )
        body_tf.word_wrap = True
        body_tf.vertical_anchor = MSO_ANCHOR.TOP

        if item.get("heading"):
            p_h = body_tf.paragraphs[0]
            _add_run(
                p_h, item["heading"],
                font_name=style.serif.latin, cjk_font=style.serif.cjk,
                size=style.type.h2, bold=True, color_hex=P.primary_dark,
            )
            p_t = body_tf.add_paragraph()
            p_t.space_before = Pt(4)
        else:
            p_t = body_tf.paragraphs[0]

        _add_inline(
            p_t, item.get("text", ""),
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.body_small, color_hex=P.text_dark,
            emphasis_color=P.primary_dark,
        )

    _add_page_footer(slide, spec, style)


# ----------------------------- SECTION DIVIDER ----------------------------


def render_section_divider(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.primary_dark)

    # Big section number on left
    num_box, num_tf = _add_textbox(
        slide,
        left=L.margin_left + 0.2, top=2.0, width=2.5, height=2.5, fill=None,
    )
    num_tf.vertical_anchor = MSO_ANCHOR.TOP
    p_num = num_tf.paragraphs[0]
    p_num.alignment = PP_ALIGN.LEFT
    _add_run(
        p_num, f"{spec.section_number:02d}",
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=140, bold=True, color_hex=P.accent,
    )

    # Heading + overview on right
    head_box, head_tf = _add_textbox(
        slide,
        left=4.0, top=2.4, width=L.slide_width - 4.5, height=1.2, fill=None,
    )
    head_tf.word_wrap = True
    p_h = head_tf.paragraphs[0]
    _add_run(
        p_h, spec.title,
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=style.type.section_header, bold=True, color_hex=P.text_light,
    )

    overview = spec.data.get("overview", "")
    if overview:
        ov_box, ov_tf = _add_textbox(
            slide,
            left=4.0, top=3.8, width=L.slide_width - 4.5, height=2.2, fill=None,
        )
        ov_tf.word_wrap = True
        ov_tf.vertical_anchor = MSO_ANCHOR.TOP
        p_ov = ov_tf.paragraphs[0]
        _add_inline(
            p_ov, overview,
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.body, color_hex=P.secondary,
            emphasis_color=P.text_light,
        )


# ----------------------------- CONTENT ------------------------------------


def render_content(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.surface)

    _add_slide_title(slide, spec.title, style, subtitle=spec.subtitle)

    blocks: List[Block] = spec.data.get("blocks", [])
    if not blocks:
        _add_page_footer(slide, spec, style)
        return

    # Body region
    top = L.body_top
    width = L.content_width
    available = L.content_height - L.title_height - L.gap_small - L.footer_height

    body_box, body_tf = _add_textbox(
        slide,
        left=L.margin_left, top=top, width=width, height=available,
        fill=None,
    )
    body_tf.word_wrap = True
    body_tf.vertical_anchor = MSO_ANCHOR.TOP

    first = True
    for block in blocks:
        if block.type == BlockType.PARAGRAPH:
            p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
            if not first:
                p.space_before = Pt(8)
            _add_inline(
                p, str(block.content),
                font_name=style.sans.latin, cjk_font=style.sans.cjk,
                size=style.type.body, color_hex=P.text_dark,
                emphasis_color=P.primary_dark,
            )
            first = False
        elif block.type == BlockType.LIST:
            for item in block.content:
                p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
                p.level = 0
                if not first:
                    p.space_before = Pt(4)
                # Bullet marker
                marker = "■  "
                _add_run(
                    p, marker,
                    font_name=style.sans.latin, cjk_font=style.sans.cjk,
                    size=style.type.body, bold=True, color_hex=P.accent,
                )
                _add_inline(
                    p, item,
                    font_name=style.sans.latin, cjk_font=style.sans.cjk,
                    size=style.type.body, color_hex=P.text_dark,
                    emphasis_color=P.primary_dark,
                )
                first = False
        elif block.type == BlockType.QUOTE:
            p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
            if not first:
                p.space_before = Pt(8)
            _add_inline(
                p, "“" + str(block.content) + "”",
                font_name=style.serif.latin, cjk_font=style.serif.cjk,
                size=style.type.body, color_hex=P.primary,
                base_italic=True,
                emphasis_color=P.accent,
            )
            first = False
        # Code blocks: skip in content layout (they belong in tech docs, not exec reports)

    _add_page_footer(slide, spec, style)


# ----------------------------- TWO COLUMN ---------------------------------


def render_two_column(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.surface)
    _add_slide_title(slide, spec.title, style)

    left_data = spec.data.get("left", {})
    right_data = spec.data.get("right", {})

    col_width = (L.content_width - L.gap_medium) / 2
    col_top = L.body_top
    col_height = L.content_height - L.title_height - L.gap_small - L.footer_height

    for i, (col_data, x) in enumerate([
        (left_data, L.margin_left),
        (right_data, L.margin_left + col_width + L.gap_medium),
    ]):
        # Column heading
        head_box, head_tf = _add_textbox(
            slide,
            left=x, top=col_top, width=col_width, height=0.5, fill=None,
        )
        p_h = head_tf.paragraphs[0]
        _add_run(
            p_h, col_data.get("heading", ""),
            font_name=style.serif.latin, cjk_font=style.serif.cjk,
            size=style.type.h2, bold=True,
            color_hex=P.primary if i == 0 else P.accent,
        )

        # Column body
        body_box, body_tf = _add_textbox(
            slide,
            left=x, top=col_top + 0.55, width=col_width, height=col_height - 0.55,
            fill=None,
        )
        body_tf.word_wrap = True
        body_tf.vertical_anchor = MSO_ANCHOR.TOP
        col_emphasis = P.primary if i == 0 else P.accent
        first = True
        for block in col_data.get("blocks", []):
            if block.type == BlockType.PARAGRAPH:
                p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
                if not first:
                    p.space_before = Pt(6)
                _add_inline(
                    p, str(block.content),
                    font_name=style.sans.latin, cjk_font=style.sans.cjk,
                    size=style.type.body_small, color_hex=P.text_dark,
                    emphasis_color=col_emphasis,
                )
                first = False
            elif block.type == BlockType.LIST:
                for item in block.content:
                    p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
                    if not first:
                        p.space_before = Pt(3)
                    _add_run(
                        p, "•  ",
                        font_name=style.sans.latin, cjk_font=style.sans.cjk,
                        size=style.type.body_small, bold=True,
                        color_hex=col_emphasis,
                    )
                    _add_inline(
                        p, item,
                        font_name=style.sans.latin, cjk_font=style.sans.cjk,
                        size=style.type.body_small, color_hex=P.text_dark,
                        emphasis_color=col_emphasis,
                    )
                    first = False
            elif block.type == BlockType.QUOTE:
                p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
                if not first:
                    p.space_before = Pt(6)
                _add_inline(
                    p, "“" + str(block.content) + "”",
                    font_name=style.serif.latin, cjk_font=style.serif.cjk,
                    size=style.type.body_small, color_hex=col_emphasis,
                    base_italic=True,
                    emphasis_color=col_emphasis,
                )
                first = False

    _add_page_footer(slide, spec, style)


# ----------------------------- STATS --------------------------------------


def render_stats(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.surface)
    _add_slide_title(slide, spec.title, style)

    stats = spec.data.get("stats", [])[:4]
    if not stats:
        _add_page_footer(slide, spec, style)
        return

    n = len(stats)
    gap = L.gap_medium
    box_width = (L.content_width - gap * (n - 1)) / n
    box_top = L.body_top + 0.6
    box_height = L.content_height - L.title_height - L.gap_small - L.footer_height - 0.6

    for i, stat in enumerate(stats):
        x = L.margin_left + i * (box_width + gap)
        # Big number
        num_box, num_tf = _add_textbox(
            slide, left=x, top=box_top, width=box_width, height=2.0, fill=None,
        )
        num_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = num_tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_run(
            p, stat["value"],
            font_name=style.serif.latin, cjk_font=style.serif.cjk,
            size=style.type.stat_big, bold=True, color_hex=P.primary,
        )
        # Label below
        label_box, label_tf = _add_textbox(
            slide, left=x, top=box_top + 2.1, width=box_width, height=1.5, fill=None,
        )
        label_tf.word_wrap = True
        p_l = label_tf.paragraphs[0]
        p_l.alignment = PP_ALIGN.CENTER
        _add_run(
            p_l, stat["label"],
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.stat_label, color_hex=P.text_muted,
        )

    _add_page_footer(slide, spec, style)


# ----------------------------- PROCESS FLOW -------------------------------


def render_process_flow(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.surface)
    _add_slide_title(slide, spec.title, style)

    steps: List[str] = spec.data.get("steps", [])[:5]
    if not steps:
        _add_page_footer(slide, spec, style)
        return

    n = len(steps)
    gap = 0.2
    arrow_width = 0.45
    total_arrow = arrow_width * (n - 1) + gap * 2 * (n - 1)
    box_width = (L.content_width - total_arrow) / n
    box_height = 2.6
    box_top = L.body_top + 0.8

    x = L.margin_left
    for i, step in enumerate(steps):
        # Step box
        step_shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x), Inches(box_top), Inches(box_width), Inches(box_height),
        )
        step_shape.fill.solid()
        step_shape.fill.fore_color.rgb = RGBColor.from_string(P.secondary)
        step_shape.line.fill.background()
        step_shape.adjustments[0] = 0.08

        # Step number badge inside
        badge = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(x + box_width / 2 - 0.4), Inches(box_top + 0.3),
            Inches(0.8), Inches(0.8),
        )
        badge.fill.solid()
        badge.fill.fore_color.rgb = RGBColor.from_string(P.primary)
        badge.line.fill.background()
        badge_tf = badge.text_frame
        badge_tf.margin_left = Inches(0)
        badge_tf.margin_right = Inches(0)
        badge_tf.margin_top = Inches(0)
        badge_tf.margin_bottom = Inches(0)
        badge_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        badge_tf.text = ""
        bp = badge_tf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        _add_run(
            bp, str(i + 1),
            font_name=style.serif.latin, cjk_font=style.serif.cjk,
            size=24, bold=True, color_hex=P.text_light,
        )

        # Step text
        text_box, text_tf = _add_textbox(
            slide,
            left=x + 0.1, top=box_top + 1.25, width=box_width - 0.2, height=box_height - 1.4,
            fill=None,
        )
        text_tf.word_wrap = True
        text_tf.vertical_anchor = MSO_ANCHOR.TOP
        p = text_tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_run(
            p, step,
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.body_small, color_hex=P.text_dark,
        )

        x += box_width
        # Arrow between steps (skip after last)
        if i < n - 1:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(x + gap), Inches(box_top + box_height / 2 - 0.2),
                Inches(arrow_width), Inches(0.4),
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = RGBColor.from_string(P.primary)
            arrow.line.fill.background()
            x += arrow_width + gap * 2

    _add_page_footer(slide, spec, style)


# ----------------------------- QUOTE --------------------------------------


def render_quote(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.primary)

    quote_text = spec.data.get("quote", "")
    if not quote_text:
        return

    # Big opening quote mark
    quote_mark_box, qm_tf = _add_textbox(
        slide, left=L.margin_left + 0.5, top=1.0, width=2.0, height=2.0, fill=None,
    )
    p_qm = qm_tf.paragraphs[0]
    _add_run(
        p_qm, "“",
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=160, bold=True, color_hex=P.accent,
    )

    # Quote text
    box, tf = _add_textbox(
        slide,
        left=2.5, top=2.0, width=L.slide_width - 3.5, height=4.0, fill=None,
    )
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    _add_inline(
        p, quote_text,
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=style.type.quote, color_hex=P.text_light,
        base_italic=True,
        emphasis_color=P.accent,
    )

    if spec.title:
        title_box, title_tf = _add_textbox(
            slide, left=2.5, top=L.slide_height - 1.0, width=L.slide_width - 3.5,
            height=0.4, fill=None,
        )
        p_t = title_tf.paragraphs[0]
        _add_run(
            p_t, "— " + spec.title,
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.body_small, color_hex=P.secondary,
        )


# ----------------------------- TABLE --------------------------------------


def render_table(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.surface)
    _add_slide_title(slide, spec.title, style)

    rows: List[List[str]] = spec.data.get("table", [])
    if not rows:
        _add_page_footer(slide, spec, style)
        return

    n_rows = len(rows)
    n_cols = max(len(r) for r in rows)
    table_width = L.content_width
    table_top = L.body_top + 0.2
    table_height = min(
        L.content_height - L.title_height - L.gap_small - L.footer_height - 0.4,
        0.55 * n_rows + 0.2,
    )

    table_shape = slide.shapes.add_table(
        n_rows, n_cols,
        Inches(L.margin_left), Inches(table_top),
        Inches(table_width), Inches(table_height),
    )
    table = table_shape.table

    for r_idx, row in enumerate(rows):
        for c_idx in range(n_cols):
            cell = table.cell(r_idx, c_idx)
            cell.text = ""
            tf = cell.text_frame
            tf.margin_left = Inches(0.08)
            tf.margin_right = Inches(0.08)
            tf.margin_top = Inches(0.04)
            tf.margin_bottom = Inches(0.04)
            tf.word_wrap = True
            p = tf.paragraphs[0]
            text = row[c_idx] if c_idx < len(row) else ""
            text = _strip_inline_markdown(text)
            is_header = r_idx == 0
            _add_run(
                p, text,
                font_name=style.serif.latin if is_header else style.sans.latin,
                cjk_font=style.serif.cjk if is_header else style.sans.cjk,
                size=style.type.body_small if is_header else style.type.caption + 1,
                bold=is_header,
                color_hex=P.text_light if is_header else P.text_dark,
            )
            # Cell fill
            cell.fill.solid()
            if is_header:
                cell.fill.fore_color.rgb = RGBColor.from_string(P.primary)
            else:
                # Zebra stripes
                shade = P.surface if r_idx % 2 == 1 else P.secondary
                cell.fill.fore_color.rgb = RGBColor.from_string(shade)

    _add_page_footer(slide, spec, style)


# ----------------------------- CONCLUSION ---------------------------------


def render_conclusion(slide, spec: SlideSpec, style: Style) -> None:
    """Like exec summary but with conclusion framing — uses primary background."""
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.primary)

    # Title in light text on dark
    box, tf = _add_textbox(
        slide,
        left=L.margin_left, top=L.margin_top, width=L.content_width, height=L.title_height,
        fill=None,
    )
    p = tf.paragraphs[0]
    _add_run(
        p, spec.title or "结论 / Conclusion",
        font_name=style.serif.latin, cjk_font=style.serif.cjk,
        size=style.type.slide_title, bold=True, color_hex=P.text_light,
    )

    takeaways = spec.data.get("takeaways", [])[:5]
    if not takeaways:
        return

    list_box, list_tf = _add_textbox(
        slide,
        left=L.margin_left + 0.3, top=L.body_top + 0.3,
        width=L.content_width - 0.6,
        height=L.content_height - L.title_height - L.gap_small - L.footer_height - 0.3,
        fill=None,
    )
    list_tf.word_wrap = True
    list_tf.vertical_anchor = MSO_ANCHOR.TOP

    first = True
    for i, item in enumerate(takeaways):
        p_item = list_tf.paragraphs[0] if first else list_tf.add_paragraph()
        if not first:
            p_item.space_before = Pt(14)
        _add_run(
            p_item, f"0{i+1}  ",
            font_name=style.serif.latin, cjk_font=style.serif.cjk,
            size=style.type.h2, bold=True, color_hex=P.accent,
        )
        _add_inline(
            p_item, item.get("text", ""),
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.body, color_hex=P.text_light,
            emphasis_color=P.secondary,
        )
        first = False


# ----------------------------- REFERENCES ---------------------------------


def render_references(slide, spec: SlideSpec, style: Style) -> None:
    L = style.layout
    P = style.palette
    _set_slide_bg(slide, P.surface)
    _add_slide_title(slide, spec.title or "参考文献 / References", style)

    refs: List[str] = spec.data.get("references", [])
    if not refs:
        _add_page_footer(slide, spec, style)
        return

    # Single column for now; could split if too many
    box, tf = _add_textbox(
        slide,
        left=L.margin_left, top=L.body_top,
        width=L.content_width,
        height=L.content_height - L.title_height - L.gap_small - L.footer_height,
        fill=None,
    )
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    first = True
    for i, ref in enumerate(refs[:14]):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        if not first:
            p.space_before = Pt(4)
        _add_run(
            p, f"[{i+1}] ",
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.caption + 1, bold=True, color_hex=P.primary,
        )
        _add_inline(
            p, ref,
            font_name=style.sans.latin, cjk_font=style.sans.cjk,
            size=style.type.caption + 1, color_hex=P.text_dark,
            emphasis_color=P.primary,
        )
        first = False

    _add_page_footer(slide, spec, style)


# ----------------------------- Dispatch -----------------------------------


_RENDERERS = {
    LayoutKind.COVER: render_cover,
    LayoutKind.EXECUTIVE_SUMMARY: render_executive_summary,
    LayoutKind.SECTION_DIVIDER: render_section_divider,
    LayoutKind.CONTENT: render_content,
    LayoutKind.TWO_COLUMN: render_two_column,
    LayoutKind.STATS: render_stats,
    LayoutKind.PROCESS_FLOW: render_process_flow,
    LayoutKind.QUOTE: render_quote,
    LayoutKind.TABLE: render_table,
    LayoutKind.CONCLUSION: render_conclusion,
    LayoutKind.REFERENCES: render_references,
}


def render_slide(prs: Presentation, spec: SlideSpec, style: Style) -> None:
    """Add one slide to the presentation per the spec."""
    blank_layout = prs.slide_layouts[6]  # Blank layout
    slide = prs.slides.add_slide(blank_layout)
    renderer = _RENDERERS.get(spec.kind)
    if renderer is None:
        # Fallback to content layout
        renderer = _RENDERERS[LayoutKind.CONTENT]
    renderer(slide, spec, style)
