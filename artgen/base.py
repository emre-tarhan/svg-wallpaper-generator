"""
Technique base class — all generative art techniques inherit from this.

To add a new technique:
  1. Subclass ``Technique`` and implement ``generate()``.
  2. Set ``slug``, ``name``, and ``description`` class attributes.
  3. Register it in ``artgen/registry.py``.
"""

from __future__ import annotations

import random

from .core import svg_open, svg_close


class Technique:
    """Base class for a generative art technique.

    Subclasses implement :meth:`generate`, which returns the inner SVG
    markup (everything inside ``<svg>...</svg>``). The base class handles
    canvas setup, resolution scaling, and the outer document wrapper.
    """

    slug: str = "base"
    name: str = "Base Technique"
    description: str = ""

    def __init__(self, width: int, height: int, seed: int | None = None, **params):
        self.w = width
        self.h = height
        self.seed = seed
        self.rng = random.Random(seed)
        self.params = params
        # Normalised scale factor — 1.0 at the default 700px reference size.
        # Techniques use this to keep visual density consistent across resolutions.
        self.scale = min(width, height) / 700.0
        # Fill in defaults for any params the subclass declares.
        for key, default in self.default_params().items():
            if key not in self.params:
                self.params[key] = default

    # ── Override points ──────────────────────────────────────

    @classmethod
    def default_params(cls) -> dict:
        """Return default parameter values. Override in subclasses."""
        return {}

    @property
    def background(self) -> str | None:
        """SVG background color, or None for transparent. Override if needed."""
        return None

    def generate(self) -> str:
        """Return inner SVG markup. Must be implemented by subclasses."""
        raise NotImplementedError

    # ── Public API ───────────────────────────────────────────

    def render(self) -> str:
        """Return a complete SVG document string."""
        parts = [svg_open(self.w, self.h, self.background)]
        body = self.generate()
        if body:
            parts.append(body)
        parts.append(svg_close())
        return "".join(parts)

    # ── Convenience ──────────────────────────────────────────

    def p(self, key):
        """Shorthand for ``self.params[key]``."""
        return self.params[key]
