"""清华学术汇报模板 — 沈阳团队风格 + gpt-image-2 配图。"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import List

from pptx import Presentation
from pptx.util import Inches

from im2ppt.config import Config
from im2ppt.parsers.markdown import Document
from im2ppt.templates import register
from im2ppt.templates._base import BaseTemplate
from im2ppt.templates.tsinghua_academic.image_prompts import build_prompt_for_spec
from im2ppt.templates.tsinghua_academic.layouts import render_slide
from im2ppt.templates.tsinghua_academic.schema import LayoutKind, SlideSpec, plan_slides
from im2ppt.templates.tsinghua_academic.style import DEFAULT_STYLE, Style
from im2ppt.visual.image_gen import ImageClient, ImageGenError

logger = logging.getLogger(__name__)


@register("tsinghua_academic")
class TsinghuaAcademic(BaseTemplate):
    template_name = "tsinghua_academic"
    display_name = "清华学术汇报 / Tsinghua Academic"
    description = (
        "清华学术+产业汇报 PPT。白底黑字蓝重点红定律，8 大布局，"
        "封面/章节/原创概念页通过 gpt-image-2 自动生成高对比想象力配图。"
    )

    def __init__(self, palette: str = "tsinghua"):
        self.style: Style = DEFAULT_STYLE

    def build(self, doc: Document, config: Config, output_path: str) -> None:
        prs = Presentation()
        prs.slide_width = Inches(self.style.layout.slide_width)
        prs.slide_height = Inches(self.style.layout.slide_height)

        slide_specs = plan_slides(doc)

        # Stage A: assign image prompts
        for spec in slide_specs:
            prompt = build_prompt_for_spec(spec)
            if prompt:
                spec.image_prompt = prompt

        # Stage B: generate images for slides with prompts (if API key set)
        if config.has_image_key:
            self._generate_images(slide_specs, config, output_path)
        else:
            logger.info("No image API key — rendering text-only (set GEZHI_IMAGE_API_KEY).")

        # Stage C: render
        for spec in slide_specs:
            render_slide(prs, spec, self.style)

        prs.save(output_path)

    def _generate_images(self, specs: List[SlideSpec], config: Config,
                         output_path: str) -> None:
        """Generate images via gpt-image-2 for all specs with image_prompt set.
        Caches by hash so re-runs reuse already-generated images."""
        out_dir = Path(output_path).parent
        cache_dir = out_dir / ".image_cache"
        client = ImageClient(
            api_key=config.image_api_key,
            base_url=config.image_base_url,
            model=config.image_model,
            timeout=config.image_timeout,
            cache_dir=cache_dir,
        )

        targets = [s for s in specs if s.image_prompt]
        logger.info("Generating %d images via %s...", len(targets), config.image_model)
        for i, spec in enumerate(targets):
            logger.info("  [%d/%d] page %d (%s): %s",
                        i + 1, len(targets), spec.page_number,
                        spec.kind.value, spec.title[:40])
            try:
                result = client.generate(
                    prompt=spec.image_prompt,
                    size=spec.image_size,
                    quality="auto",
                )
                spec.image_path = str(result.path)
                logger.info("    %s — %s",
                            "cache" if result.cached else "generated",
                            spec.image_path)
            except ImageGenError as e:
                logger.warning("    failed: %s — fallback to text-only", e)
                spec.image_path = ""
