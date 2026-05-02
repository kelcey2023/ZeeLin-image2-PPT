"""
ZeeLin image2 PPT (ZeeLinImage2PPT)
====================

Turn AI Deep Research output into editable consulting-grade PPT decks.

Usage:
    from im2ppt import generate
    generate(input_file="report.md", template="deep_research_report", output="deck.pptx")

Or via CLI:
    im2ppt generate -i report.md -t deep_research_report -o deck.pptx
"""

__version__ = "0.1.0"
__author__ = "Aggah"

from im2ppt.api import generate

__all__ = ["generate", "__version__"]
