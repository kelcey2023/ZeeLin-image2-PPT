"""
Schema for the deep_research_report template.

Decides:
  - Which layout to use for each Section (cover, exec_summary, content, two_col, stats, etc.)
  - How to chunk a long Section across multiple slides
  - When to insert section dividers vs go straight to content
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional

from im2ppt.parsers.markdown import Block, BlockType, Document, Section


class LayoutKind(str, Enum):
    COVER = "cover"
    EXECUTIVE_SUMMARY = "executive_summary"
    SECTION_DIVIDER = "section_divider"
    CONTENT = "content"
    TWO_COLUMN = "two_column"
    STATS = "stats"
    PROCESS_FLOW = "process_flow"
    QUOTE = "quote"
    TABLE = "table"
    CONCLUSION = "conclusion"
    REFERENCES = "references"


@dataclass
class SlideSpec:
    """A single slide to be rendered. Layout-specific data goes in `data`."""
    kind: LayoutKind
    title: str = ""
    subtitle: str = ""
    page_number: int = 0
    section_number: int = 0
    data: dict = None

    def __post_init__(self):
        if self.data is None:
            self.data = {}


# Heuristics --------------------------------------------------------------

_STAT_RE = re.compile(
    r"\b("
    r"\d+\.?\d*\s*%"                # percentages: 78%, 12.5%
    r"|\$\s*\d+(?:\.\d+)?\s*[BMKbmk]?"  # money: $2.4B, $500M
    r"|\d+(?:\.\d+)?\s*[xX×倍]"       # multipliers: 3x, 2.5×
    r"|\d{1,3}(?:,\d{3})+"           # large numbers: 1,200,000
    r"|\d+(?:\.\d+)?\s*(?:亿|万|千|百)"  # CJK numerics
    r")"
)


def _looks_like_stats_section(section: Section) -> bool:
    """Section is mostly bullet items each containing a strong stat."""
    list_blocks = [b for b in section.blocks if b.type == BlockType.LIST]
    if not list_blocks:
        return False
    items = list_blocks[0].content
    if len(items) < 2 or len(items) > 6:
        return False
    stat_count = sum(1 for it in items if _STAT_RE.search(it))
    return stat_count >= max(2, len(items) - 1)


def _looks_like_process_flow(section: Section) -> bool:
    """Numbered list with 3-7 items, each item briefly stating a step."""
    list_blocks = [b for b in section.blocks if b.type == BlockType.LIST]
    if not list_blocks:
        return False
    block = list_blocks[0]
    if not block.meta.get("ordered"):
        return False
    items = block.content
    if not (3 <= len(items) <= 7):
        return False
    # Steps are usually short
    avg_len = sum(len(it) for it in items) / len(items)
    return avg_len < 120


def _looks_like_two_column(section: Section) -> bool:
    """Section has two parallel sub-structures (e.g., Pros/Cons, A/B)."""
    if len(section.subsections) != 2:
        return False
    a, b = section.subsections
    return abs(len(a.all_text()) - len(b.all_text())) < max(len(a.all_text()), len(b.all_text())) * 0.6


def _has_table(section: Section) -> bool:
    return any(b.type == BlockType.TABLE for b in section.blocks)


def _has_only_quote(section: Section) -> bool:
    quote_blocks = [b for b in section.blocks if b.type == BlockType.QUOTE]
    other_blocks = [b for b in section.blocks if b.type not in (BlockType.QUOTE, BlockType.HORIZONTAL_RULE)]
    return len(quote_blocks) >= 1 and len(other_blocks) == 0


# Section-name heuristics -------------------------------------------------

_EXEC_SUMMARY_KEYWORDS = (
    "executive summary", "tl;dr", "key takeaways", "key findings",
    "摘要", "概要", "核心要点", "关键发现", "执行摘要", "tldr",
)
_CONCLUSION_KEYWORDS = (
    "conclusion", "next steps", "recommendations", "summary",
    "结论", "总结", "建议", "下一步", "未来展望",
)
_REFERENCES_KEYWORDS = (
    "references", "bibliography", "citations", "sources",
    "参考文献", "引用", "参考资料",
)


def _classify_by_heading(heading: str) -> Optional[LayoutKind]:
    h = heading.lower().strip()
    # Strip leading numbering: "1.", "一、", "（一）", "Part 1:", etc.
    h_stripped = re.sub(r"^[\(（]?[一二三四五六七八九十]+[\)）]?[、.,:：\s]+", "", h)
    h_stripped = re.sub(r"^\d+[、.,:：\s]+", "", h_stripped).strip()

    # EXEC: substring match is fine (these are usually exact headings)
    for kw in _EXEC_SUMMARY_KEYWORDS:
        if kw in h_stripped:
            return LayoutKind.EXECUTIVE_SUMMARY

    # REFERENCES: substring match
    for kw in _REFERENCES_KEYWORDS:
        if kw in h_stripped:
            return LayoutKind.REFERENCES

    # CONCLUSION: exact match only (so "政策建议" isn't classified as conclusion,
    # but "建议" or "总结" alone is)
    if h_stripped in _CONCLUSION_KEYWORDS:
        return LayoutKind.CONCLUSION

    return None


# Public planner ---------------------------------------------------------


def plan_slides(doc: Document, max_chars_per_slide: int = 700) -> List[SlideSpec]:
    """Convert a Document into an ordered list of SlideSpec instances.

    The planner makes per-section layout decisions, then chunks long sections
    across multiple content slides.
    """
    slides: List[SlideSpec] = []

    # 1. Cover
    slides.append(SlideSpec(
        kind=LayoutKind.COVER,
        title=doc.title,
        subtitle=doc.subtitle or "",
        data={
            "author": doc.author or "",
            "date": doc.date or "",
        },
    ))

    # 2. Auto-generate exec summary if no explicit one + at least 2 sections
    has_explicit_exec = any(
        _classify_by_heading(s.heading) == LayoutKind.EXECUTIVE_SUMMARY
        for s in doc.sections
    )
    if not has_explicit_exec and len(doc.sections) >= 2:
        # Pull first 1-2 sentences of each top-level section as takeaways
        takeaways = []
        for sec in doc.sections[:5]:
            if _classify_by_heading(sec.heading) in (LayoutKind.CONCLUSION, LayoutKind.REFERENCES):
                continue
            text = sec.all_text()
            # Grab first sentence
            sents = re.split(r"(?<=[。.!?！？])\s+", text.strip())
            first = (sents[0] if sents else "").strip()
            if first:
                # Trim to ~120 chars
                if len(first) > 140:
                    first = first[:140] + "…"
                takeaways.append({"heading": sec.heading, "text": first})
        if takeaways:
            slides.append(SlideSpec(
                kind=LayoutKind.EXECUTIVE_SUMMARY,
                title="核心要点 / Executive Summary",
                data={"takeaways": takeaways[:4]},
            ))

    # 3. Per-section processing
    section_num = 0
    for section in doc.sections:
        explicit_kind = _classify_by_heading(section.heading)

        if explicit_kind == LayoutKind.EXECUTIVE_SUMMARY:
            # Use the section's own list as takeaways
            list_blocks = [b for b in section.blocks if b.type == BlockType.LIST]
            takeaways = []
            if list_blocks:
                for item in list_blocks[0].content[:5]:
                    takeaways.append({"heading": "", "text": item})
            else:
                # Fall back to paragraphs
                for b in section.blocks:
                    if b.type == BlockType.PARAGRAPH:
                        takeaways.append({"heading": "", "text": str(b.content)})
                takeaways = takeaways[:4]
            slides.append(SlideSpec(
                kind=LayoutKind.EXECUTIVE_SUMMARY,
                title=section.heading,
                data={"takeaways": takeaways},
            ))
            continue

        if explicit_kind == LayoutKind.REFERENCES:
            # Pull list items as references
            refs: List[str] = []
            for b in section.blocks:
                if b.type == BlockType.LIST:
                    refs.extend(b.content)
                elif b.type == BlockType.PARAGRAPH:
                    refs.append(str(b.content))
            slides.append(SlideSpec(
                kind=LayoutKind.REFERENCES,
                title=section.heading,
                data={"references": refs or doc.citations},
            ))
            continue

        if explicit_kind == LayoutKind.CONCLUSION:
            # Single conclusion slide
            list_blocks = [b for b in section.blocks if b.type == BlockType.LIST]
            takeaways = []
            if list_blocks:
                takeaways = [{"text": it} for it in list_blocks[0].content[:5]]
            else:
                for b in section.blocks:
                    if b.type == BlockType.PARAGRAPH:
                        takeaways.append({"text": str(b.content)})
                takeaways = takeaways[:4]
            slides.append(SlideSpec(
                kind=LayoutKind.CONCLUSION,
                title=section.heading,
                data={"takeaways": takeaways},
            ))
            continue

        # Regular content section
        section_num += 1

        # Section divider (skip for very short documents)
        if len(doc.sections) >= 3:
            slides.append(SlideSpec(
                kind=LayoutKind.SECTION_DIVIDER,
                title=section.heading,
                section_number=section_num,
                data={"overview": _section_blurb(section)},
            ))

        # Decide layout for the section content
        if _looks_like_stats_section(section):
            list_blocks = [b for b in section.blocks if b.type == BlockType.LIST]
            stats = _extract_stats(list_blocks[0].content)
            slides.append(SlideSpec(
                kind=LayoutKind.STATS,
                title=section.heading,
                data={"stats": stats},
            ))
        elif _looks_like_process_flow(section):
            list_blocks = [b for b in section.blocks if b.type == BlockType.LIST]
            slides.append(SlideSpec(
                kind=LayoutKind.PROCESS_FLOW,
                title=section.heading,
                data={"steps": list_blocks[0].content},
            ))
        elif _looks_like_two_column(section):
            a, b = section.subsections
            slides.append(SlideSpec(
                kind=LayoutKind.TWO_COLUMN,
                title=section.heading,
                data={
                    "left": {"heading": a.heading, "blocks": a.blocks},
                    "right": {"heading": b.heading, "blocks": b.blocks},
                },
            ))
        elif _has_only_quote(section):
            quote_blocks = [b for b in section.blocks if b.type == BlockType.QUOTE]
            slides.append(SlideSpec(
                kind=LayoutKind.QUOTE,
                title=section.heading,
                data={"quote": quote_blocks[0].content},
            ))
        elif _has_table(section):
            table_blocks = [b for b in section.blocks if b.type == BlockType.TABLE]
            slides.append(SlideSpec(
                kind=LayoutKind.TABLE,
                title=section.heading,
                data={"table": table_blocks[0].content},
            ))
            # If section has additional content beyond the table, add a content slide
            non_table = [b for b in section.blocks if b.type != BlockType.TABLE]
            if any(b.type == BlockType.PARAGRAPH for b in non_table):
                chunks = _chunk_blocks(non_table, max_chars_per_slide)
                for chunk in chunks:
                    slides.append(SlideSpec(
                        kind=LayoutKind.CONTENT,
                        title=section.heading + " (续)",
                        data={"blocks": chunk},
                    ))
        else:
            # Default: chunk content across slides
            chunks = _chunk_blocks(section.blocks, max_chars_per_slide)
            for i, chunk in enumerate(chunks):
                title = section.heading if i == 0 else f"{section.heading} ({i+1})"
                slides.append(SlideSpec(
                    kind=LayoutKind.CONTENT,
                    title=title,
                    data={"blocks": chunk},
                ))
            # Render subsections too (each becomes its own content slide if substantive)
            for sub in section.subsections:
                sub_chunks = _chunk_blocks(sub.blocks, max_chars_per_slide)
                for chunk in sub_chunks:
                    slides.append(SlideSpec(
                        kind=LayoutKind.CONTENT,
                        title=sub.heading,
                        subtitle=section.heading,
                        data={"blocks": chunk},
                    ))

    # If no explicit conclusion was present, add a generic one
    if not any(s.kind == LayoutKind.CONCLUSION for s in slides) and len(slides) > 4:
        slides.append(SlideSpec(
            kind=LayoutKind.CONCLUSION,
            title="结论 / Conclusion",
            data={"takeaways": [{"text": "（请补充结论。可在源文档添加 ## 结论 章节。）"}]},
        ))

    # Assign page numbers
    for i, s in enumerate(slides):
        s.page_number = i + 1

    return slides


def _section_blurb(section: Section, max_chars: int = 180) -> str:
    """First paragraph of section, truncated for use in section divider.

    If the section has no direct paragraph (e.g., it goes straight into
    H3 subsections), fall through to the first subsection's first paragraph.
    """
    candidates = [section] + section.subsections
    for sec in candidates:
        for b in sec.blocks:
            if b.type == BlockType.PARAGRAPH:
                # Strip inline markdown so the divider isn't full of ** markers
                text = _strip_inline_md(str(b.content))
                if len(text) > max_chars:
                    text = text[:max_chars].rsplit(" ", 1)[0] + "…"
                return text
    return ""


# Strip inline markdown — kept here to avoid a circular import with layouts.
def _strip_inline_md(text: str) -> str:
    if not text:
        return text
    text = re.sub(r"\*\*([^*\n]+?)\*\*", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"\1", text)
    text = re.sub(r"`([^`\n]+?)`", r"\1", text)
    return text


def _extract_stats(items: List[str]) -> List[dict]:
    """Turn list items like '78% of users prefer X' into stat dicts."""
    out: List[dict] = []
    for item in items[:4]:  # Max 4 stats per slide
        clean = _strip_inline_md(item)
        m = _STAT_RE.search(clean)
        if not m:
            continue
        stat = m.group(1)
        # Label = remainder of item, truncated
        label = (clean[:m.start()] + clean[m.end():]).strip(" ,—-:")
        if len(label) > 60:
            label = label[:60].rsplit(" ", 1)[0] + "…"
        out.append({"value": stat, "label": label})
    return out


def _block_chars(block: Block) -> int:
    if block.type in (BlockType.PARAGRAPH, BlockType.QUOTE):
        return len(str(block.content))
    if block.type == BlockType.LIST:
        return sum(len(it) for it in block.content)
    if block.type == BlockType.TABLE:
        return sum(sum(len(c) for c in row) for row in block.content)
    return 0


def _chunk_blocks(blocks: List[Block], max_chars: int) -> List[List[Block]]:
    """Greedy chunk: pack blocks until char budget is exhausted, then start a new chunk."""
    relevant = [b for b in blocks if b.type != BlockType.HORIZONTAL_RULE]
    if not relevant:
        return [[]]
    chunks: List[List[Block]] = []
    current: List[Block] = []
    current_chars = 0
    for block in relevant:
        size = _block_chars(block)
        if current and current_chars + size > max_chars:
            chunks.append(current)
            current = [block]
            current_chars = size
        else:
            current.append(block)
            current_chars += size
    if current:
        chunks.append(current)
    return chunks
