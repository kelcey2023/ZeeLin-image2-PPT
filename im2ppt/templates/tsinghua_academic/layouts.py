"""
Layout renderers for tsinghua_academic template.

Implements the 8 visual layout templates from the skill (Hero/Cover, Chapter,
Timeline, Split, Pyramid, Dashboard, Flywheel, Matrix) plus content/concept/
quote/closing variants. All renderers use python-pptx native shapes — no
external image generation required. Visual richness comes from bold typography
+ geometric construction + strong color contrast (black/blue/red on white).
"""
from __future__ import annotations

import math
import re as _re
from typing import List

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

from im2ppt.parsers.markdown import Block, BlockType
from im2ppt.templates.tsinghua_academic.schema import LayoutKind, SlideSpec
from im2ppt.templates.tsinghua_academic.style import Style


# ============================================================
# Low-level helpers
# ============================================================

def _set_cjk(run, font_name: str) -> None:
    """Apply East Asian font (python-pptx doesn't expose this directly)."""
    rPr = run._r.get_or_add_rPr()
    for ea in rPr.findall(qn("a:ea")):
        rPr.remove(ea)
    ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", font_name)


def _add_run(p, text, *, font, cjk, size, bold=False, italic=False, color="1A1A1A"):
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    _set_cjk(run, cjk)
    return run


_INLINE_RE = _re.compile(r"(\*\*[^*\n]+?\*\*|\*[^*\n]+?\*|`[^`\n]+?`)")


def _add_inline(p, text, *, font, cjk, size, color="1A1A1A",
                emphasis_color=None, base_bold=False, base_italic=False):
    """Render markdown inline emphasis as styled runs.
    **bold** → emphasis_color (or color), bold
    *italic* → italic
    `code` → plain text
    """
    if not text:
        return
    if emphasis_color is None:
        emphasis_color = color
    parts = _INLINE_RE.split(text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            _add_run(p, part[2:-2], font=font, cjk=cjk, size=size,
                     bold=True, italic=base_italic, color=emphasis_color)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            _add_run(p, part[1:-1], font=font, cjk=cjk, size=size,
                     bold=base_bold, italic=True, color=color)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            _add_run(p, part[1:-1], font=font, cjk=cjk, size=size,
                     bold=base_bold, italic=base_italic, color=color)
        else:
            _add_run(p, part, font=font, cjk=cjk, size=size,
                     bold=base_bold, italic=base_italic, color=color)


def _strip_md(text: str) -> str:
    if not text:
        return text
    text = _re.sub(r"\*\*([^*\n]+?)\*\*", r"\1", text)
    text = _re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"\1", text)
    text = _re.sub(r"`([^`\n]+?)`", r"\1", text)
    return text


def _add_textbox(slide, *, left, top, width, height, fill=None, line=None, line_w=0.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height),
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
        shape.line.width = Pt(line_w)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    tf.text = ""
    return shape, tf


def _set_bg(slide, color: str):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor.from_string(color)


def _add_circle(slide, *, cx, cy, r, fill, line=None, line_w=0.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(cx - r), Inches(cy - r), Inches(r * 2), Inches(r * 2),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(fill)
    if line:
        shape.line.color.rgb = RGBColor.from_string(line)
        shape.line.width = Pt(line_w)
    else:
        shape.line.fill.background()
    return shape


def _add_text_in_circle(slide, text, *, cx, cy, r, font, cjk, size, color="FFFFFF", bold=True):
    box, tf = _add_textbox(slide, left=cx - r, top=cy - r,
                           width=r * 2, height=r * 2, fill=None)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _add_run(p, text, font=font, cjk=cjk, size=size, bold=bold, color=color)


# ============================================================
# Common chrome (footer, slide title)
# ============================================================

def _add_footer(slide, spec: SlideSpec, style: Style, *, dark=False):
    L = style.layout
    P = style.palette
    color = P.text_light if dark else P.text_muted
    parts = [style.footer_attribution, style.footer_date]
    text = "  ·  ".join(parts)
    box, tf = _add_textbox(slide, left=L.margin_left,
                           top=L.slide_height - L.footer_height - 0.1,
                           width=L.content_width - 1.0, height=L.footer_height)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    _add_run(p, text, font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, color=color)
    # Page number
    pg_box, pg_tf = _add_textbox(slide,
                                 left=L.slide_width - 1.2,
                                 top=L.slide_height - L.footer_height - 0.1,
                                 width=1.0, height=L.footer_height)
    p2 = pg_tf.paragraphs[0]
    p2.alignment = PP_ALIGN.RIGHT
    _add_run(p2, f"{spec.page_number:02d}",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, color=color)


def _add_slide_title(slide, spec: SlideSpec, style: Style):
    """Universal slide title at top-left.

    Layout pattern: small red square accent | Title (28pt black bold) | optional blue subtitle.
    The small square is the only decorative element — provides visual consistency
    across all content slides without adding 'AI slop' decorative lines.
    """
    L = style.layout
    P = style.palette

    # Subtle red square accent (3mm × 3mm) to the left of title
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(L.margin_left), Inches(L.margin_top + 0.18),
        Inches(0.12), Inches(0.12),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor.from_string(P.accent)
    accent.line.fill.background()

    # Title text — offset right of the accent square
    box, tf = _add_textbox(slide, left=L.margin_left + 0.28, top=L.margin_top,
                           width=L.content_width - 0.28, height=L.title_height)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    _add_run(p, spec.title, font=style.serif.latin, cjk=style.serif.cjk,
             size=style.type.slide_title, bold=True, color=P.primary)
    if spec.subtitle:
        p2 = tf.add_paragraph()
        p2.space_before = Pt(3)
        _add_run(p2, spec.subtitle, font=style.sans.latin, cjk=style.sans.cjk,
                 size=style.type.body, bold=False, color=P.secondary)


# ============================================================
# 1. COVER (Hero Image style for cover)
# ============================================================

def render_cover(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)

    has_image = bool(spec.image_path)
    if has_image:
        # Right 55% image — gives more breathing room for title on left
        img_left = L.slide_width * 0.45
        img_top = 0
        img_w = L.slide_width * 0.55
        img_h = L.slide_height
        slide.shapes.add_picture(spec.image_path,
                                 Inches(img_left), Inches(img_top),
                                 Inches(img_w), Inches(img_h))
        text_max_x = L.slide_width * 0.45
    else:
        text_max_x = L.slide_width

    title_w = text_max_x - L.margin_left - 0.4

    # Top eyebrow with red accent square
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(L.margin_left), Inches(0.78),
        Inches(0.14), Inches(0.14),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor.from_string(P.accent)
    accent.line.fill.background()

    box, tf = _add_textbox(slide, left=L.margin_left + 0.3, top=0.72,
                           width=title_w - 0.3, height=0.3)
    p = tf.paragraphs[0]
    _add_run(p, spec.eyebrow or "DEEP RESEARCH REPORT  ·  深度研究报告",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, bold=True, color=P.secondary)

    # Title — slightly smaller when image is present (less width)
    title_box, title_tf = _add_textbox(slide, left=L.margin_left,
                                       top=2.5, width=title_w, height=2.6)
    title_tf.word_wrap = True
    p_title = title_tf.paragraphs[0]
    title_size = style.type.cover_title - 4 if has_image else style.type.cover_title
    _add_run(p_title, spec.title,
             font=style.serif.latin, cjk=style.serif.cjk,
             size=title_size,
             bold=True, color=P.primary)

    # Subtitle (blue)
    if spec.subtitle:
        sub_box, sub_tf = _add_textbox(slide, left=L.margin_left,
                                       top=5.3, width=title_w, height=0.8)
        sub_tf.word_wrap = True
        p_sub = sub_tf.paragraphs[0]
        _add_run(p_sub, spec.subtitle,
                 font=style.sans.latin, cjk=style.sans.cjk,
                 size=style.type.cover_subtitle, color=P.secondary)

    # Author + date at bottom
    meta_parts = []
    if spec.data.get("author"):
        meta_parts.append(spec.data["author"])
    if spec.data.get("date"):
        meta_parts.append(spec.data["date"])
    if meta_parts:
        meta_box, meta_tf = _add_textbox(slide, left=L.margin_left,
                                         top=L.slide_height - 1.0,
                                         width=title_w, height=0.4)
        p = meta_tf.paragraphs[0]
        _add_run(p, "  /  ".join(meta_parts),
                 font=style.sans.latin, cjk=style.sans.cjk,
                 size=style.type.body, color=P.text_dark)


# ============================================================
# 2. TOC
# ============================================================

def render_toc(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)

    # Red accent square (consistent with all other slide titles)
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(L.margin_left), Inches(L.margin_top + 0.18),
        Inches(0.12), Inches(0.12),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor.from_string(P.accent)
    accent.line.fill.background()

    # Title at top — same size as all other slide titles for consistency
    title_box, title_tf = _add_textbox(slide, left=L.margin_left + 0.28, top=L.margin_top,
                                       width=L.content_width - 0.28, height=0.55)
    p = title_tf.paragraphs[0]
    _add_run(p, spec.title or "目录",
             font=style.serif.latin, cjk=style.serif.cjk,
             size=style.type.slide_title, bold=True, color=P.primary)

    # English label
    eyebrow_box, eyebrow_tf = _add_textbox(slide, left=L.margin_left + 0.28, top=L.margin_top + 0.6,
                                           width=L.content_width, height=0.3)
    p = eyebrow_tf.paragraphs[0]
    _add_run(p, "CONTENTS",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, bold=True, color=P.secondary)

    # Items in two columns
    items = spec.data.get("items", [])
    if not items:
        _add_footer(slide, spec, style)
        return

    n = len(items)
    cols = 2 if n > 5 else 1
    rows = math.ceil(n / cols)
    col_width = (L.content_width - 0.5) / cols
    item_top = L.margin_top + 1.4
    item_height = (L.content_height - 1.6 - L.footer_height) / rows

    for i, item in enumerate(items):
        col = i // rows
        row = i % rows
        x = L.margin_left + col * (col_width + 0.5)
        y = item_top + row * item_height

        # Number — slightly smaller for elegance
        num_box, num_tf = _add_textbox(slide, left=x, top=y, width=0.6, height=item_height)
        num_tf.vertical_anchor = MSO_ANCHOR.TOP
        p = num_tf.paragraphs[0]
        _add_run(p, f"{i+1:02d}",
                 font=style.serif.latin, cjk=style.serif.cjk,
                 size=style.type.h2, bold=True, color=P.accent)

        # Item text
        txt_box, txt_tf = _add_textbox(slide, left=x + 0.6, top=y + 0.05,
                                       width=col_width - 0.6, height=item_height)
        txt_tf.vertical_anchor = MSO_ANCHOR.TOP
        txt_tf.word_wrap = True
        p = txt_tf.paragraphs[0]
        _add_inline(p, _strip_md(item),
                    font=style.sans.latin, cjk=style.sans.cjk,
                    size=style.type.body, color=P.primary,
                    emphasis_color=P.secondary)

    _add_footer(slide, spec, style)


# ============================================================
# 3. CHAPTER (transition)
# ============================================================

def render_chapter(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)

    has_image = bool(spec.image_path)
    if has_image:
        # Image on right 55%
        img_left = L.slide_width * 0.45
        img_top = 0.5
        img_w = L.slide_width * 0.55
        img_h = L.slide_height - 1.0
        slide.shapes.add_picture(spec.image_path,
                                 Inches(img_left), Inches(img_top),
                                 Inches(img_w), Inches(img_h))
        text_max_x = L.slide_width * 0.45
    else:
        text_max_x = L.slide_width

    # Big chapter number on left (red, large)
    num_box, num_tf = _add_textbox(slide, left=L.margin_left + 0.3, top=1.5,
                                   width=2.5, height=2.4)
    num_tf.vertical_anchor = MSO_ANCHOR.TOP
    p = num_tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    _add_run(p, f"{spec.section_number:02d}",
             font=style.serif.latin, cjk=style.serif.cjk,
             size=style.type.chapter_number, bold=True, color=P.accent)

    # Subtle "CHAPTER" eyebrow only — no "第 N 章" duplication of the big number
    lbl_box, lbl_tf = _add_textbox(slide, left=L.margin_left + 0.3, top=3.7,
                                   width=2.8, height=0.4)
    p = lbl_tf.paragraphs[0]
    _add_run(p, "CHAPTER",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, bold=True, color=P.secondary)

    # Strip redundant "第N章 ·" / "第N章·" / "第N章 -" prefix from title
    # so the heading reads cleanly without duplicating the big number above.
    import re as _local_re
    clean_title = _local_re.sub(
        r"^\s*第[一二三四五六七八九十百零\d]+章\s*[·:：、,，\-—]\s*",
        "",
        spec.title or ""
    ).strip()

    # Heading
    if has_image:
        head_box, head_tf = _add_textbox(slide, left=L.margin_left + 0.3, top=4.4,
                                         width=text_max_x - L.margin_left - 0.6, height=1.0)
    else:
        head_box, head_tf = _add_textbox(slide, left=4.0, top=2.6,
                                         width=L.slide_width - 4.5, height=1.5)
    head_tf.word_wrap = True
    p = head_tf.paragraphs[0]
    _add_run(p, clean_title,
             font=style.serif.latin, cjk=style.serif.cjk,
             size=style.type.chapter_title_img if has_image else style.type.chapter_title,
             bold=True, color=P.primary)

    # Subtitle / blurb
    if spec.subtitle:
        # Truncate when image is present to prevent footer collision
        blurb = spec.subtitle
        if has_image and len(blurb) > 75:
            blurb = blurb[:75].rsplit("，", 1)[0] + "…"
        if has_image:
            sub_box, sub_tf = _add_textbox(slide, left=L.margin_left + 0.3, top=5.5,
                                           width=text_max_x - L.margin_left - 0.6, height=1.4)
        else:
            sub_box, sub_tf = _add_textbox(slide, left=4.0, top=4.0,
                                           width=L.slide_width - 4.5, height=2.5)
        sub_tf.word_wrap = True
        sub_tf.vertical_anchor = MSO_ANCHOR.TOP
        p = sub_tf.paragraphs[0]
        _add_inline(p, blurb,
                    font=style.sans.latin, cjk=style.sans.cjk,
                    size=style.type.body_small if has_image else style.type.body,
                    color=P.text_dark, emphasis_color=P.secondary)

    _add_footer(slide, spec, style)


# ============================================================
# 4. CONCEPT (Hero Image — original concept page)
# ============================================================

def render_concept(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)

    has_image = bool(spec.image_path)

    # Top-right "团队首创概念" badge
    badge_box, badge_tf = _add_textbox(slide, left=L.slide_width - 2.8, top=0.5,
                                       width=2.5, height=0.35)
    p = badge_tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    _add_run(p, spec.eyebrow or "原创概念  ·  团队首创",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, bold=True, color=P.accent)

    # Eyebrow on left
    eyebrow_box, eyebrow_tf = _add_textbox(slide, left=L.margin_left, top=0.5,
                                           width=4, height=0.35)
    p = eyebrow_tf.paragraphs[0]
    _add_run(p, "ORIGINAL CONCEPT",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, bold=True, color=P.secondary)

    if has_image:
        # Layout: title + formula on left top, image on right, points at bottom
        # Image right 40% taking middle vertical
        img_left = L.slide_width * 0.6
        img_top = 1.1
        img_w = L.slide_width * 0.4 - 0.3
        img_h = 3.8
        slide.shapes.add_picture(spec.image_path,
                                 Inches(img_left), Inches(img_top),
                                 Inches(img_w), Inches(img_h))
        title_w = L.slide_width * 0.6 - L.margin_left - 0.2
    else:
        title_w = L.content_width

    # Big concept title (red, sized to fit available space)
    title_box, title_tf = _add_textbox(slide, left=L.margin_left, top=1.1,
                                       width=title_w, height=1.3)
    title_tf.word_wrap = True
    p = title_tf.paragraphs[0]
    title_size = style.type.concept_title - 6 if has_image else style.type.concept_title
    _add_run(p, spec.title,
             font=style.serif.latin, cjk=style.serif.cjk,
             size=title_size,
             bold=True, color=P.accent)

    # Formula box (red border, blue formula text inside)
    formula = spec.data.get("formula", "")
    formula_y = 2.5
    if formula:
        f_box, f_tf = _add_textbox(slide, left=L.margin_left, top=formula_y,
                                   width=title_w, height=0.75,
                                   fill=None, line=P.accent, line_w=1.5)
        f_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = f_tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_inline(p, formula,
                    font=style.serif.latin, cjk=style.serif.cjk,
                    size=style.type.formula,
                    color=P.secondary,
                    base_bold=True,
                    emphasis_color=P.accent)
        formula_y += 1.0

    # Description paragraph
    desc = spec.data.get("description", "")
    desc_y = formula_y
    if desc:
        d_box, d_tf = _add_textbox(slide, left=L.margin_left, top=desc_y,
                                   width=title_w, height=1.2)
        d_tf.word_wrap = True
        p = d_tf.paragraphs[0]
        _add_inline(p, desc,
                    font=style.sans.latin, cjk=style.sans.cjk,
                    size=style.type.body_small,
                    color=P.text_dark, emphasis_color=P.secondary)
        desc_y += 1.2

    # Numbered points (3-5)
    points = spec.data.get("points", [])[:4]
    if points:
        pt_top = max(desc_y + 0.2, 5.1)
        pt_height = (L.slide_height - pt_top - L.footer_height - 0.2)
        n = len(points)
        col_width = (L.content_width - (n - 1) * 0.3) / n if n > 0 else 0
        for i, item in enumerate(points):
            x = L.margin_left + i * (col_width + 0.3)
            n_box, n_tf = _add_textbox(slide, left=x, top=pt_top,
                                       width=col_width, height=0.6)
            p = n_tf.paragraphs[0]
            _add_run(p, f"{['①','②','③','④','⑤'][i]}",
                     font=style.serif.latin, cjk=style.serif.cjk,
                     size=style.type.h2 + 4, bold=True, color=P.secondary)
            t_box, t_tf = _add_textbox(slide, left=x, top=pt_top + 0.6,
                                       width=col_width, height=pt_height - 0.6)
            t_tf.word_wrap = True
            t_tf.vertical_anchor = MSO_ANCHOR.TOP
            p = t_tf.paragraphs[0]
            _add_inline(p, _strip_md(item),
                        font=style.sans.latin, cjk=style.sans.cjk,
                        size=style.type.body_small, color=P.text_dark,
                        emphasis_color=P.accent)

    _add_footer(slide, spec, style)


# ============================================================
# 5. CONTENT (standard text-heavy)
# ============================================================

def render_content(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)
    _add_slide_title(slide, spec, style)

    blocks = spec.data.get("blocks", [])
    if not blocks:
        _add_footer(slide, spec, style)
        return

    body_top = L.body_top + 0.3
    body_height = L.content_height - L.title_height - 0.3 - L.footer_height
    body_box, body_tf = _add_textbox(slide, left=L.margin_left, top=body_top,
                                     width=L.content_width, height=body_height)
    body_tf.word_wrap = True
    body_tf.vertical_anchor = MSO_ANCHOR.TOP

    first = True
    for block in blocks:
        if block.type == BlockType.PARAGRAPH:
            p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
            if not first:
                p.space_before = Pt(8)
            _add_inline(p, _strip_md(str(block.content)),
                        font=style.sans.latin, cjk=style.sans.cjk,
                        size=style.type.body, color=P.text_dark,
                        emphasis_color=P.secondary)
            first = False
        elif block.type == BlockType.LIST:
            for item in block.content:
                p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
                if not first:
                    p.space_before = Pt(4)
                _add_run(p, "●  ",
                         font=style.sans.latin, cjk=style.sans.cjk,
                         size=style.type.body, bold=True, color=P.accent)
                _add_inline(p, _strip_md(item),
                            font=style.sans.latin, cjk=style.sans.cjk,
                            size=style.type.body, color=P.text_dark,
                            emphasis_color=P.secondary)
                first = False
        elif block.type == BlockType.QUOTE:
            p = body_tf.paragraphs[0] if first else body_tf.add_paragraph()
            if not first:
                p.space_before = Pt(8)
            _add_inline(p, "“" + _strip_md(str(block.content)) + "”",
                        font=style.serif.latin, cjk=style.serif.cjk,
                        size=style.type.h2, color=P.accent,
                        base_italic=True, base_bold=True,
                        emphasis_color=P.accent)
            first = False

    _add_footer(slide, spec, style)


# ============================================================
# 6. QUOTE (golden quote / 金句)
# ============================================================

def render_quote(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)

    # Top accent square + eyebrow (consistent pattern)
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(L.margin_left), Inches(L.margin_top + 0.06),
        Inches(0.12), Inches(0.12),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor.from_string(P.accent)
    accent.line.fill.background()

    e_box, e_tf = _add_textbox(slide, left=L.margin_left + 0.28, top=L.margin_top,
                               width=L.content_width, height=0.3)
    p = e_tf.paragraphs[0]
    _add_run(p, "KEY INSIGHT  ·  核心洞察",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, bold=True, color=P.secondary)

    # Decorative red opening quote mark — smaller, more elegant
    qm_box, qm_tf = _add_textbox(slide, left=L.margin_left + 0.3, top=1.4,
                                 width=1.2, height=1.2)
    p = qm_tf.paragraphs[0]
    _add_run(p, "“",
             font=style.serif.latin, cjk=style.serif.cjk,
             size=110, bold=True, color=P.accent)

    # Quote text — black for body, red emphasis on **bold**, large but not overwhelming
    quote = spec.data.get("quote", "")
    q_box, q_tf = _add_textbox(slide, left=L.margin_left + 0.4, top=2.5,
                               width=L.content_width - 0.4, height=3.0)
    q_tf.word_wrap = True
    q_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = q_tf.paragraphs[0]
    _add_inline(p, _strip_md(quote),
                font=style.serif.latin, cjk=style.serif.cjk,
                size=style.type.quote, color=P.primary,
                base_bold=True,
                emphasis_color=P.accent)

    # Attribution
    attr = spec.data.get("attribution", "") or spec.title
    if attr:
        a_box, a_tf = _add_textbox(slide, left=L.margin_left + 0.4, top=5.9,
                                   width=L.content_width - 0.4, height=0.5)
        p = a_tf.paragraphs[0]
        _add_run(p, "—  " + _strip_md(attr),
                 font=style.sans.latin, cjk=style.sans.cjk,
                 size=style.type.body, color=P.secondary)

    _add_footer(slide, spec, style)


# ============================================================
# 7. PYRAMID (3-4 layer architecture)
# ============================================================

def render_pyramid(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)
    _add_slide_title(slide, spec, style)

    tiers = spec.data.get("tiers", [])[:5]
    n = len(tiers)
    if n == 0:
        _add_footer(slide, spec, style)
        return

    cx = L.slide_width / 2
    pyramid_top_y = L.body_top + 0.5
    pyramid_bottom_y = L.slide_height - L.footer_height - 0.4
    pyramid_h = pyramid_bottom_y - pyramid_top_y

    tier_h = (pyramid_h - 0.05 * (n - 1)) / n
    base_w = min(9.0, L.content_width - 0.5)
    top_w = 3.0

    # tiers[0] is the conceptual top of the pyramid (narrowest, "goal")
    # tiers[-1] is the foundation (widest)
    for i in range(n):
        # Width interpolation: top tier is narrowest, bottom widest
        ratio = i / max(1, n - 1)
        w = top_w + (base_w - top_w) * ratio
        y = pyramid_top_y + i * (tier_h + 0.05)
        x = cx - w / 2

        # Color: top red (goal), middle blue, bottom black foundation
        if i == 0:
            fill_color = P.accent
            text_color = P.text_light
        elif i == n - 1:
            fill_color = P.primary
            text_color = P.text_light
        else:
            fill_color = P.secondary
            text_color = P.text_light

        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(y),
            Inches(w), Inches(tier_h),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor.from_string(fill_color)
        shape.line.fill.background()

        # Tier text inside
        tf = shape.text_frame
        tf.margin_left = Inches(0.15)
        tf.margin_right = Inches(0.15)
        tf.margin_top = Inches(0.05)
        tf.margin_bottom = Inches(0.05)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.word_wrap = True
        tf.text = ""
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER

        text = _strip_md(tiers[i])
        # Split on first colon if present
        head, _, body = text.partition("：") if "：" in text else (text, "", "")
        if not head:
            head, body = text, ""

        _add_run(p, head, font=style.serif.latin, cjk=style.serif.cjk,
                 size=style.type.body, bold=True, color=text_color)
        if body:
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(2)
            _add_run(p2, body, font=style.sans.latin, cjk=style.sans.cjk,
                     size=style.type.body_small, color=text_color)

    _add_footer(slide, spec, style)


# ============================================================
# 8. TIMELINE (horizontal)
# ============================================================

def render_timeline(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)
    _add_slide_title(slide, spec, style)

    steps = spec.data.get("steps", [])[:6]
    n = len(steps)
    if n == 0:
        _add_footer(slide, spec, style)
        return

    # Horizontal line through middle of body region
    body_top = L.body_top + 0.5
    available_h = L.content_height - L.title_height - 0.5 - L.footer_height
    line_y = body_top + available_h / 2

    # Horizontal black line
    line_shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(L.margin_left + 0.3), Inches(line_y - 0.02),
        Inches(L.content_width - 0.6), Inches(0.04),
    )
    line_shape.fill.solid()
    line_shape.fill.fore_color.rgb = RGBColor.from_string(P.primary)
    line_shape.line.fill.background()

    spacing = (L.content_width - 0.6) / (n - 1) if n > 1 else 0
    for i, step in enumerate(steps):
        cx = L.margin_left + 0.3 + i * spacing if n > 1 else L.slide_width / 2
        # Big circle (alternating blue/red)
        circle_color = P.secondary if i % 2 == 0 else P.accent
        _add_circle(slide, cx=cx, cy=line_y, r=0.32, fill=circle_color)
        # Number inside circle
        _add_text_in_circle(slide, str(i + 1), cx=cx, cy=line_y, r=0.32,
                            font=style.serif.latin, cjk=style.serif.cjk,
                            size=20, color=P.text_light)

        # Step text — alternate above/below
        text = _strip_md(step)
        # Split text on first colon/dash if any: heading vs body
        head, _, body = text.partition("：") if "：" in text else (text, "", "")
        if not head:
            head, body = text, ""

        is_above = i % 2 == 0
        # More space between line and label so they don't crowd circles
        text_y = line_y - 1.85 if is_above else line_y + 0.65
        text_h = 1.1
        text_w = min(2.4, spacing * 1.05) if n > 1 else 4
        text_x = cx - text_w / 2

        box, tf = _add_textbox(slide, left=text_x, top=text_y,
                               width=text_w, height=text_h)
        tf.word_wrap = True
        # For above-line: anchor TOP so text starts at the top of the box (away from line)
        # For below-line: anchor TOP so text starts just below the circle
        tf.vertical_anchor = MSO_ANCHOR.TOP

        # Heading (bold, primary)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_run(p, head,
                 font=style.serif.latin, cjk=style.serif.cjk,
                 size=style.type.body_small, bold=True, color=P.primary)
        if body:
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(2)
            _add_run(p2, body,
                     font=style.sans.latin, cjk=style.sans.cjk,
                     size=style.type.caption + 1, color=P.text_muted)

    _add_footer(slide, spec, style)


# ============================================================
# 9. SPLIT (Split-Screen Comparison)
# ============================================================

def render_split(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)
    _add_slide_title(slide, spec, style)

    left = spec.data.get("left", {})
    right = spec.data.get("right", {})

    # Vertical divider line in middle
    cx = L.slide_width / 2
    body_top = L.body_top + 0.2
    body_h = L.content_height - L.title_height - 0.2 - L.footer_height - 0.2
    div = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(cx - 0.01), Inches(body_top), Inches(0.02), Inches(body_h),
    )
    div.fill.solid()
    div.fill.fore_color.rgb = RGBColor.from_string(P.rule)
    div.line.fill.background()

    col_w = (L.content_width - 0.5) / 2

    for i, (col, x) in enumerate([(left, L.margin_left),
                                  (right, cx + 0.25)]):
        # Heading
        h_box, h_tf = _add_textbox(slide, left=x, top=body_top, width=col_w, height=0.6)
        p = h_tf.paragraphs[0]
        head_color = P.secondary if i == 0 else P.accent
        _add_run(p, _strip_md(col.get("heading", "")),
                 font=style.serif.latin, cjk=style.serif.cjk,
                 size=style.type.h2, bold=True, color=head_color)

        # Body
        b_box, b_tf = _add_textbox(slide, left=x, top=body_top + 0.7,
                                   width=col_w, height=body_h - 0.7)
        b_tf.word_wrap = True
        b_tf.vertical_anchor = MSO_ANCHOR.TOP

        first = True
        for block in col.get("blocks", []):
            if block.type == BlockType.PARAGRAPH:
                p = b_tf.paragraphs[0] if first else b_tf.add_paragraph()
                if not first:
                    p.space_before = Pt(6)
                _add_inline(p, _strip_md(str(block.content)),
                            font=style.sans.latin, cjk=style.sans.cjk,
                            size=style.type.body_small, color=P.text_dark,
                            emphasis_color=head_color)
                first = False
            elif block.type == BlockType.LIST:
                for item in block.content:
                    p = b_tf.paragraphs[0] if first else b_tf.add_paragraph()
                    if not first:
                        p.space_before = Pt(3)
                    _add_run(p, "●  ",
                             font=style.sans.latin, cjk=style.sans.cjk,
                             size=style.type.body_small, bold=True, color=head_color)
                    _add_inline(p, _strip_md(item),
                                font=style.sans.latin, cjk=style.sans.cjk,
                                size=style.type.body_small, color=P.text_dark,
                                emphasis_color=head_color)
                    first = False

    _add_footer(slide, spec, style)


# ============================================================
# 10. DASHBOARD (data with big stats)
# ============================================================

def render_dashboard(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)
    _add_slide_title(slide, spec, style)

    stats = spec.data.get("stats", [])[:4]
    n = len(stats)
    if n == 0:
        _add_footer(slide, spec, style)
        return

    body_top = L.body_top + 0.5
    body_h = L.content_height - L.title_height - 0.5 - L.footer_height
    gap = 0.4
    box_w = (L.content_width - gap * (n - 1)) / n

    for i, stat in enumerate(stats):
        x = L.margin_left + i * (box_w + gap)
        # Big number (red for first, alternating blue)
        num_color = P.accent if i == 0 else P.secondary
        # Auto-scale font based on value length to prevent wrapping
        value = stat["value"] or "—"
        if len(value) <= 3:
            num_size = style.type.stat_big
        elif len(value) <= 5:
            num_size = int(style.type.stat_big * 0.75)
        elif len(value) <= 7:
            num_size = int(style.type.stat_big * 0.6)
        else:
            num_size = int(style.type.stat_big * 0.5)
        n_box, n_tf = _add_textbox(slide, left=x, top=body_top,
                                   width=box_w, height=2.5)
        n_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        n_tf.word_wrap = False  # prevent ugly wrapping; rely on font scale
        p = n_tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_run(p, value,
                 font=style.serif.latin, cjk=style.serif.cjk,
                 size=num_size, bold=True, color=num_color)

        # Label below
        l_box, l_tf = _add_textbox(slide, left=x, top=body_top + 2.6,
                                   width=box_w, height=body_h - 2.6)
        l_tf.word_wrap = True
        l_tf.vertical_anchor = MSO_ANCHOR.TOP
        p = l_tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_run(p, _strip_md(stat["label"]),
                 font=style.sans.latin, cjk=style.sans.cjk,
                 size=style.type.body_small, color=P.text_dark)

    _add_footer(slide, spec, style)


# ============================================================
# 11. FLYWHEEL (circular cycle)
# ============================================================

def render_flywheel(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)
    _add_slide_title(slide, spec, style)

    nodes = spec.data.get("nodes", [])[:6]
    n = len(nodes)
    if n == 0:
        _add_footer(slide, spec, style)
        return

    body_top = L.body_top + 0.3
    body_h = L.content_height - L.title_height - 0.3 - L.footer_height
    cx = L.slide_width / 2
    cy = body_top + body_h / 2
    # Smaller wheel so labels have room outside it
    radius = min(body_h / 2 - 0.3, 1.5)

    # Center circle
    _add_circle(slide, cx=cx, cy=cy, r=0.5, fill=P.primary)
    _add_text_in_circle(slide, "飞轮", cx=cx, cy=cy, r=0.5,
                        font=style.serif.latin, cjk=style.serif.cjk,
                        size=14, color=P.text_light)

    # Nodes around
    node_r = 0.5
    text_offset = 1.6      # outer offset from wheel center
    text_w = 2.0
    text_h = 0.85
    for i, node in enumerate(nodes):
        angle = -math.pi / 2 + 2 * math.pi * i / n  # start at top
        nx = cx + radius * math.cos(angle)
        ny = cy + radius * math.sin(angle)
        # Alternate node colors
        node_color = P.secondary if i % 2 == 0 else P.accent
        _add_circle(slide, cx=nx, cy=ny, r=node_r, fill=node_color)
        _add_text_in_circle(slide, str(i + 1), cx=nx, cy=ny, r=node_r,
                            font=style.serif.latin, cjk=style.serif.cjk,
                            size=22, color=P.text_light)

        # Label outside the node — split heading from body
        text = _strip_md(node)
        head, _, body = text.partition("：") if "：" in text else (text, "", "")
        if not head:
            head, body = text, ""

        # Position text label well outside the wheel — beyond the node circle
        tx_center = cx + (radius + text_offset) * math.cos(angle)
        ty_center = cy + (radius + text_offset) * math.sin(angle)
        text_x = tx_center - text_w / 2
        text_y = ty_center - text_h / 2
        # Clamp to slide bounds
        text_x = max(0.1, min(L.slide_width - text_w - 0.1, text_x))
        text_y = max(body_top, min(body_top + body_h - text_h, text_y))

        box, tf = _add_textbox(slide, left=text_x, top=text_y,
                               width=text_w, height=text_h)
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_run(p, head,
                 font=style.serif.latin, cjk=style.serif.cjk,
                 size=style.type.body_small, bold=True, color=node_color)
        if body:
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(1)
            _add_run(p2, body[:24] + ("…" if len(body) > 24 else ""),
                     font=style.sans.latin, cjk=style.sans.cjk,
                     size=style.type.caption, color=P.text_muted)

    _add_footer(slide, spec, style)


# ============================================================
# 12. MATRIX (2x2 grid)
# ============================================================

def render_matrix(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)
    _add_slide_title(slide, spec, style)

    cells = spec.data.get("cells", [])[:6]
    n = len(cells)
    if n == 0:
        _add_footer(slide, spec, style)
        return

    body_top = L.body_top + 0.3
    body_h = L.content_height - L.title_height - 0.3 - L.footer_height
    # 2 cols × ceil(n/2) rows; cap at 3 rows
    cols = 2 if n <= 4 else 3
    rows = math.ceil(n / cols)
    gap = 0.3
    cell_w = (L.content_width - gap * (cols - 1)) / cols
    cell_h = (body_h - gap * (rows - 1)) / rows

    accent_colors = [P.accent, P.secondary, P.primary, P.accent, P.secondary, P.primary]

    for i, cell in enumerate(cells):
        row = i // cols
        col = i % cols
        x = L.margin_left + col * (cell_w + gap)
        y = body_top + row * (cell_h + gap)

        # Cell background — very subtle, just a thin colored top border
        cell_color = accent_colors[i % len(accent_colors)]
        # Top accent bar
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(y), Inches(cell_w), Inches(0.06),
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = RGBColor.from_string(cell_color)
        bar.line.fill.background()

        # Cell number in corner — use h2 size for consistency
        n_box, n_tf = _add_textbox(slide, left=x + 0.15, top=y + 0.2,
                                   width=0.7, height=0.6)
        p = n_tf.paragraphs[0]
        _add_run(p, f"{i+1:02d}",
                 font=style.serif.latin, cjk=style.serif.cjk,
                 size=style.type.h2 + 2, bold=True, color=cell_color)

        # Cell text (heading + body)
        text = _strip_md(cell)
        head, _, body = text.partition("：") if "：" in text else (text, "", "")
        if not head:
            head, body = text, ""

        t_box, t_tf = _add_textbox(slide, left=x + 0.95, top=y + 0.2,
                                   width=cell_w - 1.05, height=cell_h - 0.3)
        t_tf.word_wrap = True
        t_tf.vertical_anchor = MSO_ANCHOR.TOP
        p = t_tf.paragraphs[0]
        _add_run(p, head,
                 font=style.serif.latin, cjk=style.serif.cjk,
                 size=style.type.h2 - 4, bold=True, color=P.primary)
        if body:
            p2 = t_tf.add_paragraph()
            p2.space_before = Pt(4)
            _add_inline(p2, body,
                        font=style.sans.latin, cjk=style.sans.cjk,
                        size=style.type.body_small, color=P.text_dark,
                        emphasis_color=cell_color)

    _add_footer(slide, spec, style)


# ============================================================
# 13. CLOSING
# ============================================================

def render_closing(slide, spec: SlideSpec, style: Style):
    L = style.layout
    P = style.palette
    _set_bg(slide, P.surface)

    has_image = bool(spec.image_path)
    if has_image:
        # Centered illustration above title
        img_w = 4.0
        img_h = 2.5
        img_x = (L.slide_width - img_w) / 2
        img_y = 0.7
        slide.shapes.add_picture(spec.image_path,
                                 Inches(img_x), Inches(img_y),
                                 Inches(img_w), Inches(img_h))
        eyebrow_y = 3.4
        title_y = 3.8
        sub_y = 5.2
    else:
        eyebrow_y = 2.8
        title_y = 3.2
        sub_y = 4.6

    # Eyebrow
    e_box, e_tf = _add_textbox(slide, left=L.margin_left, top=eyebrow_y,
                               width=L.content_width, height=0.4)
    p = e_tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _add_run(p, "THANK YOU",
             font=style.sans.latin, cjk=style.sans.cjk,
             size=style.type.caption, bold=True, color=P.secondary)

    # Big text
    t_box, t_tf = _add_textbox(slide, left=L.margin_left, top=title_y,
                               width=L.content_width, height=1.2)
    p = t_tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _add_run(p, spec.title or "感谢观看",
             font=style.serif.latin, cjk=style.serif.cjk,
             size=style.type.cover_title, bold=True, color=P.primary)

    # Subtitle
    if spec.subtitle:
        s_box, s_tf = _add_textbox(slide, left=L.margin_left, top=sub_y,
                                   width=L.content_width, height=1.2)
        s_tf.word_wrap = True
        p = s_tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _add_inline(p, _strip_md(spec.subtitle),
                    font=style.sans.latin, cjk=style.sans.cjk,
                    size=style.type.body, color=P.text_dark,
                    emphasis_color=P.secondary)

    _add_footer(slide, spec, style)


# ============================================================
# Dispatch
# ============================================================

_RENDERERS = {
    LayoutKind.COVER: render_cover,
    LayoutKind.TOC: render_toc,
    LayoutKind.CHAPTER: render_chapter,
    LayoutKind.CONCEPT: render_concept,
    LayoutKind.CONTENT: render_content,
    LayoutKind.QUOTE: render_quote,
    LayoutKind.PYRAMID: render_pyramid,
    LayoutKind.TIMELINE: render_timeline,
    LayoutKind.SPLIT: render_split,
    LayoutKind.DASHBOARD: render_dashboard,
    LayoutKind.STATS: render_dashboard,           # alias
    LayoutKind.FLYWHEEL: render_flywheel,
    LayoutKind.MATRIX: render_matrix,
    LayoutKind.PROCESS: render_timeline,           # alias
    LayoutKind.CLOSING: render_closing,
}


def render_slide(prs: Presentation, spec: SlideSpec, style: Style) -> None:
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    renderer = _RENDERERS.get(spec.kind, render_content)
    renderer(slide, spec, style)
