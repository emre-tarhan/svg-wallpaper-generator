"""
artgen — a dependency-free procedural art generator.

All modules use only the Python standard library. Import the package to
access techniques programmatically, or run ``python artgen.py`` from the
project root for the CLI.
"""

from .core import hsl, svg_open, svg_close, save_svg, detect_converter, render_png
from .base import Technique
from .registry import REGISTRY, PRESETS, get_technique, list_techniques, add_preset
from .gallery import build_gallery

__version__ = "2.0.0"
__all__ = [
    "Technique", "REGISTRY", "PRESETS",
    "get_technique", "list_techniques",
    "hsl", "svg_open", "svg_close", "save_svg",
    "detect_converter", "render_png",
]
