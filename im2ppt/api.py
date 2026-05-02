"""High-level public API for ZeeLinImage2PPT."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from im2ppt.config import Config
from im2ppt.parsers.markdown import parse_markdown_file
from im2ppt.templates import get_template


def generate(
    input_file: str | Path,
    output: str | Path,
    template: str = "deep_research_report",
    palette: str = "midnight",
    config: Optional[Config] = None,
) -> Path:
    """
    Generate a PPTX from a markdown source file.

    Parameters
    ----------
    input_file : str | Path
        Path to a markdown file (e.g., AI Deep Research output).
    output : str | Path
        Output .pptx path.
    template : str
        Template name. Default "deep_research_report".
    palette : str
        Color palette name (midnight / charcoal / ocean).
    config : Config, optional
        Runtime config (API keys etc.). If None, loaded from environment.

    Returns
    -------
    Path
        Path to the generated .pptx.
    """
    input_path = Path(input_file)
    output_path = Path(output)

    if config is None:
        config = Config.from_env()

    doc = parse_markdown_file(input_path)
    template_cls = get_template(template)
    template_inst = template_cls(palette=palette)
    template_inst.build(doc, config, str(output_path))
    return output_path
