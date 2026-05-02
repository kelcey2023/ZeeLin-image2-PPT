"""CLI entry: `im2ppt generate -i input.md -o output.pptx`"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.logging import RichHandler

from im2ppt import __version__, generate
from im2ppt.config import Config
from im2ppt.templates import list_templates

console = Console()


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="%H:%M:%S",
        handlers=[RichHandler(console=console, rich_tracebacks=True, show_path=False)],
    )


@click.group()
@click.version_option(__version__, prog_name="im2ppt")
def main():
    """ZeeLin image2 PPT — Turn AI Deep Research output into editable PPT."""
    pass


@main.command(name="generate")
@click.option("-i", "--input", "input_file", required=True, type=click.Path(exists=True),
              help="Source markdown file.")
@click.option("-o", "--output", required=True, type=click.Path(),
              help="Output .pptx path.")
@click.option("-t", "--template", default="deep_research_report",
              help="Template name.")
@click.option("-p", "--palette", default="midnight",
              type=click.Choice(["midnight", "charcoal", "ocean"]),
              help="Color palette.")
@click.option("-v", "--verbose", is_flag=True, help="Verbose logging.")
def cmd_generate(input_file, output, template, palette, verbose):
    """Generate a PPTX from a markdown source."""
    _setup_logging(verbose)
    console.print(f"[bold cyan]ZeeLin image2 PPT[/bold cyan] v{__version__}")
    console.print(f"  Input:    {input_file}")
    console.print(f"  Template: {template} (palette: {palette})")
    console.print(f"  Output:   {output}")

    try:
        path = generate(
            input_file=input_file,
            output=output,
            template=template,
            palette=palette,
        )
    except Exception as e:
        console.print(f"[bold red]✗ Generation failed:[/bold red] {e}")
        if verbose:
            console.print_exception()
        sys.exit(1)

    size_kb = path.stat().st_size / 1024
    console.print(f"[bold green]✓ Done[/bold green] — {path} ({size_kb:.1f} KB)")


@main.command(name="list-templates")
def cmd_list():
    """List available templates."""
    from im2ppt.templates import _REGISTRY, get_template
    # Trigger lazy load
    list_templates()
    console.print("[bold]Available templates:[/bold]")
    for name in list_templates():
        cls = get_template(name)
        console.print(f"  [cyan]{name}[/cyan]  —  {getattr(cls, 'description', '')}")


@main.command(name="check-config")
def cmd_check_config():
    """Inspect resolved configuration (without leaking the API key)."""
    cfg = Config.from_env()
    console.print("[bold]Resolved configuration:[/bold]")
    console.print(f"  Image API key:    {'✓ set' if cfg.image_api_key else '✗ not set'}")
    console.print(f"  Image base URL:   {cfg.image_base_url}")
    console.print(f"  Image model:      {cfg.image_model}")
    console.print(f"  Image timeout:    {cfg.image_timeout}s")
    console.print(f"  Image gen on:     {cfg.generate_images}")
    console.print(f"  LLM API key:      {'✓ set' if cfg.llm_api_key else '✗ not set'}")
    console.print(f"  LLM model:        {cfg.llm_model}")


if __name__ == "__main__":
    main()
