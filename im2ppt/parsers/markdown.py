"""
Markdown parser for ZeeLinImage2PPT.

Parses a markdown file (especially AI Deep Research outputs from Claude Research,
OpenAI Deep Research, Perplexity Pro, etc.) into a structured Document tree:

    Document
      ├─ frontmatter (YAML, optional)
      ├─ title (from first H1 if no frontmatter title)
      └─ sections (list of Section)
           ├─ heading (str)
           ├─ level (int, 1-6)
           └─ blocks (list of Block)
                ├─ paragraph
                ├─ list
                ├─ table
                ├─ quote
                ├─ code
                ├─ image
                └─ stats (heuristically extracted: "78%", "$2.4B", etc.)

The parser also extracts citations in [^1] / [1] / (Author, Year) form.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, List, Optional

import yaml


class BlockType(str, Enum):
    PARAGRAPH = "paragraph"
    LIST = "list"
    TABLE = "table"
    QUOTE = "quote"
    CODE = "code"
    IMAGE = "image"
    HORIZONTAL_RULE = "hr"


@dataclass
class Block:
    type: BlockType
    content: Any  # str for paragraph/quote/code, list[str] for list, list[list[str]] for table
    meta: dict = field(default_factory=dict)


@dataclass
class Section:
    heading: str
    level: int
    blocks: List[Block] = field(default_factory=list)
    subsections: List["Section"] = field(default_factory=list)

    def all_text(self) -> str:
        """Concatenate all paragraph/quote text (for word-count + summary heuristics)."""
        parts: List[str] = []
        for b in self.blocks:
            if b.type in (BlockType.PARAGRAPH, BlockType.QUOTE):
                parts.append(str(b.content))
            elif b.type == BlockType.LIST:
                parts.extend(b.content)
        for sub in self.subsections:
            parts.append(sub.all_text())
        return "\n".join(parts)


@dataclass
class Document:
    title: str
    sections: List[Section] = field(default_factory=list)
    frontmatter: dict = field(default_factory=dict)
    citations: List[str] = field(default_factory=list)

    @property
    def subtitle(self) -> Optional[str]:
        return self.frontmatter.get("subtitle")

    @property
    def author(self) -> Optional[str]:
        return self.frontmatter.get("author")

    @property
    def date(self) -> Optional[str]:
        return self.frontmatter.get("date")


# ----------------------------- Parsing -------------------------------------

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def _extract_frontmatter(text: str) -> tuple[dict, str]:
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    rest = text[m.end():]
    return meta, rest


def _parse_table(lines: List[str]) -> Optional[List[List[str]]]:
    """Parse a markdown table from lines. Returns None if not a valid table."""
    if len(lines) < 2:
        return None
    if not all("|" in ln for ln in lines):
        return None
    # Second line should be separator like |---|---|
    sep = lines[1].strip().strip("|")
    if not re.match(r"^[\s\-:|]+$", lines[1].strip()):
        return None
    rows = []
    for ln in [lines[0]] + lines[2:]:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        rows.append(cells)
    return rows


def _looks_like_list_item(line: str) -> bool:
    return bool(re.match(r"^\s*([-*+]|\d+\.)\s+", line))


def _strip_list_marker(line: str) -> str:
    return re.sub(r"^\s*([-*+]|\d+\.)\s+", "", line)


def _parse_blocks(text: str) -> List[Block]:
    """Parse the body of a section into blocks."""
    blocks: List[Block] = []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip blank lines
        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^(\*{3,}|-{3,}|_{3,})\s*$", stripped):
            blocks.append(Block(type=BlockType.HORIZONTAL_RULE, content=""))
            i += 1
            continue

        # Code fence
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: List[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing fence
            blocks.append(Block(
                type=BlockType.CODE,
                content="\n".join(code_lines),
                meta={"lang": lang},
            ))
            continue

        # Image: ![alt](url)
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", stripped)
        if img_match:
            blocks.append(Block(
                type=BlockType.IMAGE,
                content=img_match.group(2),
                meta={"alt": img_match.group(1)},
            ))
            i += 1
            continue

        # Block quote
        if stripped.startswith(">"):
            quote_lines: List[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            blocks.append(Block(type=BlockType.QUOTE, content=" ".join(quote_lines).strip()))
            continue

        # Table (look ahead for separator row)
        if "|" in line and i + 1 < len(lines) and re.match(r"^[\s\-:|]+$", lines[i+1].strip()) and "|" in lines[i+1]:
            table_lines = [line, lines[i+1]]
            j = i + 2
            while j < len(lines) and "|" in lines[j] and lines[j].strip():
                table_lines.append(lines[j])
                j += 1
            parsed = _parse_table(table_lines)
            if parsed:
                blocks.append(Block(type=BlockType.TABLE, content=parsed))
                i = j
                continue

        # List
        if _looks_like_list_item(line):
            items: List[str] = []
            ordered = bool(re.match(r"^\s*\d+\.\s+", line))
            while i < len(lines) and (
                _looks_like_list_item(lines[i])
                or (lines[i].startswith(("  ", "\t")) and lines[i].strip())
            ):
                if _looks_like_list_item(lines[i]):
                    items.append(_strip_list_marker(lines[i]).strip())
                else:
                    # Continuation line (indented under previous item)
                    if items:
                        items[-1] += " " + lines[i].strip()
                i += 1
            blocks.append(Block(
                type=BlockType.LIST,
                content=items,
                meta={"ordered": ordered},
            ))
            continue

        # Paragraph (collect until blank line or block boundary)
        para_lines: List[str] = []
        while i < len(lines) and lines[i].strip() and not _looks_like_list_item(lines[i]) \
                and not lines[i].strip().startswith((">", "```", "#", "!")):
            # Stop at table boundary
            if "|" in lines[i] and i + 1 < len(lines) and re.match(r"^[\s\-:|]+$", lines[i+1].strip()):
                break
            para_lines.append(lines[i].strip())
            i += 1
        if para_lines:
            blocks.append(Block(type=BlockType.PARAGRAPH, content=" ".join(para_lines)))

    return blocks


_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def parse_markdown(content: str) -> Document:
    """Parse markdown text into a Document structure."""
    frontmatter, body = _extract_frontmatter(content)

    # Find all headings + their positions
    lines = body.split("\n")
    heading_indices: List[tuple[int, int, str]] = []  # (line_idx, level, text)
    in_code = False
    for i, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = _HEADING_RE.match(line)
        if m:
            heading_indices.append((i, len(m.group(1)), m.group(2).strip()))

    # Determine document title
    title = frontmatter.get("title")
    if not title and heading_indices and heading_indices[0][1] == 1:
        title = heading_indices[0][2]
    if not title:
        title = "Untitled Report"

    # Skip leading H1 if it's the doc title (avoid duplicating it as a section)
    if heading_indices and heading_indices[0][1] == 1 and heading_indices[0][2] == title:
        heading_indices = heading_indices[1:]

    # Build sections — flat list keyed off H2/H3
    sections: List[Section] = []
    if not heading_indices:
        # No headings — treat entire body as one section
        blocks = _parse_blocks(body)
        if blocks:
            sections.append(Section(heading=title, level=2, blocks=blocks))
    else:
        for idx, (line_idx, level, text) in enumerate(heading_indices):
            start = line_idx + 1
            end = heading_indices[idx + 1][0] if idx + 1 < len(heading_indices) else len(lines)
            section_text = "\n".join(lines[start:end])
            blocks = _parse_blocks(section_text)
            sections.append(Section(heading=text, level=level, blocks=blocks))

    # Roll up subsections (H3 under H2)
    rolled: List[Section] = []
    for sec in sections:
        if sec.level <= 2:
            rolled.append(sec)
        else:
            if rolled:
                rolled[-1].subsections.append(sec)
            else:
                # Promote orphan subsection to top-level
                rolled.append(sec)

    # Extract citations heuristically
    citations: List[str] = []
    for m in re.finditer(r"\[\^(\w+)\]:\s*(.+)", body):
        citations.append(m.group(2).strip())

    return Document(
        title=title,
        sections=rolled,
        frontmatter=frontmatter,
        citations=citations,
    )


def parse_markdown_file(path: Path | str) -> Document:
    p = Path(path)
    return parse_markdown(p.read_text(encoding="utf-8"))
