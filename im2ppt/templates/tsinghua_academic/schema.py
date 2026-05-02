"""
Schema for tsinghua_academic template.

Defines 10 layout kinds covering the skill's 8 layout templates plus cover/conclusion.
Layout intent is read from `<!-- layout: NAME -->` HTML comments at the start of a section.
Falls back to heuristic detection when no hint provided.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Any

from im2ppt.parsers.markdown import Block, BlockType, Document, Section


class LayoutKind(str, Enum):
    COVER = "cover"
    TOC = "toc"                       # 目录
    CHAPTER = "chapter"                # 章节扉页
    CONCEPT = "concept"                # 原创概念页 (Hero Image)
    CONTENT = "content"                # 标准内容页
    QUOTE = "quote"                    # 金句页
    PYRAMID = "pyramid"                # 金字塔架构
    TIMELINE = "timeline"              # 时间线 / 路线图
    SPLIT = "split"                    # 双栏对比
    DASHBOARD = "dashboard"            # 数据仪表盘
    FLYWHEEL = "flywheel"              # 飞轮 / 循环
    MATRIX = "matrix"                  # 矩阵 / 2x2 网格
    STATS = "stats"                    # 大数字陈列
    PROCESS = "process"                # 流程步骤 (alt to timeline)
    CLOSING = "closing"                # 封底


@dataclass
class SlideSpec:
    kind: LayoutKind
    title: str = ""
    subtitle: str = ""
    eyebrow: str = ""                  # 上方小标签 (如"原创概念"/"章节扉页")
    page_number: int = 0
    section_number: int = 0
    data: dict = field(default_factory=dict)
    # gpt-image-2 integration: prompt is set by planner, path by builder
    image_prompt: str = ""             # If non-empty, builder will generate via gpt-image-2
    image_path: str = ""               # Filled in by builder after generation
    image_size: str = "1536x1024"      # 16:9 ratio for slide imagery


# Layout hint regex — appears anywhere within first 200 chars after section heading
_HINT_RE = re.compile(r"<!--\s*layout:\s*([a-z_]+)\s*-->", re.IGNORECASE)
_CONCEPT_RE = re.compile(r"<!--\s*concept(?:\s*:\s*([^-]+))?\s*-->", re.IGNORECASE)


def _detect_layout_hint(blocks: List[Block]) -> Optional[LayoutKind]:
    """Look for <!-- layout: xxx --> in first text block."""
    for b in blocks[:3]:
        if b.type == BlockType.PARAGRAPH:
            m = _HINT_RE.search(str(b.content))
            if m:
                name = m.group(1).strip().lower()
                try:
                    return LayoutKind(name)
                except ValueError:
                    return None
    return None


def _is_concept_section(section: Section) -> bool:
    """Check if section is marked as an original concept page."""
    for b in section.blocks[:3]:
        if b.type == BlockType.PARAGRAPH:
            if _CONCEPT_RE.search(str(b.content)):
                return True
    return False


def _strip_hints(text: str) -> str:
    """Remove HTML hint comments from text."""
    text = _HINT_RE.sub("", text)
    text = _CONCEPT_RE.sub("", text)
    return text.strip()


def _strip_inline_md(text: str) -> str:
    """Remove markdown emphasis markers."""
    if not text:
        return text
    text = re.sub(r"\*\*([^*\n]+?)\*\*", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"\1", text)
    text = re.sub(r"`([^`\n]+?)`", r"\1", text)
    return text


def _extract_blurb(blocks: List[Block], max_chars: int = 180) -> str:
    for b in blocks:
        if b.type == BlockType.PARAGRAPH:
            text = _strip_hints(_strip_inline_md(str(b.content)))
            if not text:
                continue
            if len(text) > max_chars:
                text = text[:max_chars].rsplit(" ", 1)[0] + "…"
            return text
    return ""


def _clean_blocks(blocks: List[Block]) -> List[Block]:
    """Strip layout hint comments from paragraph contents."""
    cleaned = []
    for b in blocks:
        if b.type == BlockType.PARAGRAPH:
            text = _strip_hints(str(b.content))
            if text:
                cleaned.append(Block(type=BlockType.PARAGRAPH, content=text, meta=b.meta))
        else:
            cleaned.append(b)
    return cleaned


# Section heading classifications
_TOC_KEYWORDS = ("目录", "contents", "table of contents")
_INTRO_KEYWORDS = ("引言", "前言", "introduction", "preface")


def plan_slides(doc: Document) -> List[SlideSpec]:
    """Convert Document into ordered SlideSpec list using layout hints."""
    slides: List[SlideSpec] = []

    # 1. Cover
    slides.append(SlideSpec(
        kind=LayoutKind.COVER,
        title=doc.title,
        subtitle=doc.subtitle or "",
        eyebrow="DEEP RESEARCH REPORT  ·  深度研究报告",
        data={
            "author": doc.author or "",
            "date": doc.date or "",
        },
    ))

    section_num = 0
    for section in doc.sections:
        cleaned_blocks = _clean_blocks(section.blocks)
        layout_hint = _detect_layout_hint(section.blocks)
        is_concept = _is_concept_section(section)

        # TOC layout
        if any(kw in section.heading.lower() for kw in _TOC_KEYWORDS):
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            items = list_blocks[0].content if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.TOC,
                title=section.heading,
                data={"items": items},
            ))
            continue

        # Concept page (Hero Image style — for original concepts)
        if is_concept:
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            paras = [str(b.content) for b in cleaned_blocks if b.type == BlockType.PARAGRAPH]
            # First non-hint paragraph = formula/definition
            formula = ""
            description = ""
            for p in paras:
                p_clean = _strip_hints(p)
                if p_clean and not formula:
                    formula = p_clean
                elif p_clean and not description:
                    description = p_clean
                    break
            points = list_blocks[0].content if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.CONCEPT,
                title=section.heading,
                subtitle=formula,
                eyebrow="原创概念  ·  团队首创",
                data={
                    "formula": formula,
                    "description": description,
                    "points": points,
                },
            ))
            continue

        # Explicit hints
        if layout_hint == LayoutKind.CHAPTER:
            section_num += 1
            slides.append(SlideSpec(
                kind=LayoutKind.CHAPTER,
                title=section.heading,
                section_number=section_num,
                subtitle=_extract_blurb(cleaned_blocks),
            ))
            continue

        if layout_hint == LayoutKind.PYRAMID:
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            tiers = list_blocks[0].content if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.PYRAMID,
                title=section.heading,
                subtitle=_extract_blurb(cleaned_blocks, 100),
                data={"tiers": tiers},
            ))
            continue

        if layout_hint == LayoutKind.TIMELINE:
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            steps = list_blocks[0].content if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.TIMELINE,
                title=section.heading,
                subtitle=_extract_blurb(cleaned_blocks, 100),
                data={"steps": steps},
            ))
            continue

        if layout_hint == LayoutKind.SPLIT:
            # Expects two H3 subsections OR two list blocks
            if len(section.subsections) >= 2:
                a, b = section.subsections[:2]
                slides.append(SlideSpec(
                    kind=LayoutKind.SPLIT,
                    title=section.heading,
                    data={
                        "left": {"heading": a.heading, "blocks": _clean_blocks(a.blocks)},
                        "right": {"heading": b.heading, "blocks": _clean_blocks(b.blocks)},
                    },
                ))
                continue
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            if len(list_blocks) >= 2:
                slides.append(SlideSpec(
                    kind=LayoutKind.SPLIT,
                    title=section.heading,
                    data={
                        "left": {"heading": "", "blocks": [list_blocks[0]]},
                        "right": {"heading": "", "blocks": [list_blocks[1]]},
                    },
                ))
                continue

        if layout_hint == LayoutKind.DASHBOARD:
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            stats = _extract_stats(list_blocks[0].content) if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.DASHBOARD,
                title=section.heading,
                subtitle=_extract_blurb(cleaned_blocks, 100),
                data={"stats": stats},
            ))
            continue

        if layout_hint == LayoutKind.FLYWHEEL:
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            nodes = list_blocks[0].content if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.FLYWHEEL,
                title=section.heading,
                subtitle=_extract_blurb(cleaned_blocks, 100),
                data={"nodes": nodes},
            ))
            continue

        if layout_hint == LayoutKind.MATRIX:
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            cells = list_blocks[0].content if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.MATRIX,
                title=section.heading,
                subtitle=_extract_blurb(cleaned_blocks, 100),
                data={"cells": cells},
            ))
            continue

        if layout_hint == LayoutKind.QUOTE:
            quote_blocks = [b for b in cleaned_blocks if b.type == BlockType.QUOTE]
            paras = [str(b.content) for b in cleaned_blocks if b.type == BlockType.PARAGRAPH]
            quote_text = str(quote_blocks[0].content) if quote_blocks else (paras[0] if paras else "")
            attribution = paras[1] if len(paras) > 1 else ""
            slides.append(SlideSpec(
                kind=LayoutKind.QUOTE,
                title=section.heading,
                data={"quote": quote_text, "attribution": attribution},
            ))
            continue

        if layout_hint == LayoutKind.STATS:
            list_blocks = [b for b in cleaned_blocks if b.type == BlockType.LIST]
            stats = _extract_stats(list_blocks[0].content) if list_blocks else []
            slides.append(SlideSpec(
                kind=LayoutKind.STATS,
                title=section.heading,
                subtitle=_extract_blurb(cleaned_blocks, 100),
                data={"stats": stats},
            ))
            continue

        if layout_hint == LayoutKind.CLOSING:
            slides.append(SlideSpec(
                kind=LayoutKind.CLOSING,
                title=section.heading,
                subtitle=_extract_blurb(cleaned_blocks),
            ))
            continue

        # Default: content layout
        slides.append(SlideSpec(
            kind=LayoutKind.CONTENT,
            title=section.heading,
            data={"blocks": cleaned_blocks},
        ))
        # Render subsections as their own content slides
        for sub in section.subsections:
            sub_blocks = _clean_blocks(sub.blocks)
            if sub_blocks:
                slides.append(SlideSpec(
                    kind=LayoutKind.CONTENT,
                    title=sub.heading,
                    subtitle=section.heading,
                    data={"blocks": sub_blocks},
                ))

    # Page numbering
    for i, s in enumerate(slides):
        s.page_number = i + 1

    return slides


_STAT_RE = re.compile(
    r"("
    r"\d+\.?\d*\s*%"
    r"|\$\s*\d+(?:\.\d+)?\s*[BMKbmk]?"
    r"|\d+(?:\.\d+)?\s*[xX×倍]"
    r"|\d{1,3}(?:,\d{3})+"
    r"|\d+(?:\.\d+)?\s*(?:亿|万|千|百|MB|GB|KB|TB)"
    r")"
)
# (re already imported at top)

# Generic number+unit fallback — catches anything like "870 tok/s", "8 位", "100 亿"
_NUM_UNIT_RE = re.compile(
    r"(\d+(?:\.\d+)?)"
    r"\s*"
    r"((?:tok/s|位|亿|万|千|百|名|岁|天|小时|分钟|秒|x|×|倍|MB|GB|KB|TB|个|人|篇|部|条|次|轮|期|B|M|K)?)"
)


def _extract_stats(items: List[str]) -> List[dict]:
    out = []
    for item in items[:4]:
        clean = _strip_inline_md(_strip_hints(item))
        # First try the strong stat pattern
        m = _STAT_RE.search(clean)
        if m:
            stat = m.group(1).strip()
            label = (clean[:m.start()] + clean[m.end():]).strip(" ,—-:。.")
            if len(label) > 60:
                label = label[:60].rsplit(" ", 1)[0] + "…"
            out.append({"value": stat, "label": label})
            continue
        # Fallback: find LARGEST number anywhere with unit
        # Pick the last reasonable number+unit pair (often the result/conclusion in CN sentences)
        matches = list(_NUM_UNIT_RE.finditer(clean))
        # Filter out matches where the number is too small or part of a model name
        meaningful = [m for m in matches
                      if not (m.start() > 0 and clean[m.start()-1].isalpha())]
        if meaningful:
            # Take the LAST one (typically the result number)
            m2 = meaningful[-1]
            num = m2.group(1)
            unit = m2.group(2) or ""
            value = f"{num}{unit}".strip()
            label = (clean[:m2.start()] + clean[m2.end():]).strip(" ,—-:。.")
            if len(label) > 60:
                label = label[:60].rsplit(" ", 1)[0] + "…"
            out.append({"value": value, "label": label})
            continue
        # Last resort
        out.append({"value": "—", "label": clean[:80]})
    return out
