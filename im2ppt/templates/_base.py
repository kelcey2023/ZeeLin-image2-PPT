"""Base classes for templates."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from pptx import Presentation as PresentationType
    from im2ppt.parsers.markdown import Document
    from im2ppt.config import Config


class BaseTemplate(ABC):
    """Each template encodes a specific document genre's structure + style."""

    template_name: str = "base"
    display_name: str = "Base Template"
    description: str = ""

    # Slide dimensions (16:9 by default)
    slide_width_inches: float = 13.333
    slide_height_inches: float = 7.5

    @abstractmethod
    def build(self, doc: "Document", config: "Config", output_path: str) -> None:
        """Render the parsed Document to a PPTX file."""
        raise NotImplementedError
