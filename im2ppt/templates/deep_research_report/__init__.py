"""
深度研究报告 (Deep Research Report) — the v0.1 flagship template.

Optimized for AI Deep Research output (Claude Research / OpenAI Deep Research /
Perplexity Pro markdown reports). Produces consulting-grade editable PPT.
"""
from __future__ import annotations

from pptx import Presentation
from pptx.util import Inches

from im2ppt.config import Config
from im2ppt.parsers.markdown import Document
from im2ppt.templates import register
from im2ppt.templates._base import BaseTemplate
from im2ppt.templates.deep_research_report.layouts import render_slide
from im2ppt.templates.deep_research_report.schema import plan_slides
from im2ppt.templates.deep_research_report.style import (
    DEFAULT_STYLE,
    PALETTES,
    Style,
)


@register("deep_research_report")
class DeepResearchReport(BaseTemplate):
    template_name = "deep_research_report"
    display_name = "深度研究报告 / Deep Research Report"
    description = (
        "Consulting-grade editable PPT for AI Deep Research outputs. "
        "Auto-detects exec summary, key stats, process flows, comparisons, references."
    )

    def __init__(self, palette: str = "midnight"):
        if palette not in PALETTES:
            raise ValueError(f"Unknown palette '{palette}'. Choose from: {list(PALETTES)}")
        self.style: Style = Style(palette=PALETTES[palette])

    def build(self, doc: Document, config: Config, output_path: str) -> None:
        prs = Presentation()
        prs.slide_width = Inches(self.style.layout.slide_width)
        prs.slide_height = Inches(self.style.layout.slide_height)

        slide_specs = plan_slides(doc)
        for spec in slide_specs:
            render_slide(prs, spec, self.style)

        prs.save(output_path)
