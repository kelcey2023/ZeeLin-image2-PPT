"""Input parsers: markdown, deep research outputs, etc."""
from im2ppt.parsers.markdown import parse_markdown, Document, Section, Block, BlockType

__all__ = ["parse_markdown", "Document", "Section", "Block", "BlockType"]
