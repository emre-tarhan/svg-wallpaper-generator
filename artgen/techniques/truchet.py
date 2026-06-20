"""Truchet mosaic — geometric tiles with randomized arc orientations."""

from __future__ import annotations

import math

from ..base import Technique
from ..core import hsl
from ..registry import register


@register
class TruchetMosaic(Technique):
    slug = "truchet"
    name = "Truchet Mosaic"
    description = "Grid tiles with two quarter-arcs each; neighbors join into flowing curves."

    @classmethod
    def default_params(cls):
        return dict(hue_base=220, hue_range=40, sat=70, light=60,
                    cell_size=50, stroke_width=5, accent_ratio=0.15)

    @property
    def background(self):
        return hsl(self.p("hue_base"), 25, 8)

    def generate(self):
        rng = self.rng
        cell = self.p("cell_size")
        r = cell / 2
        sw = self.p("stroke_width")
        fg = hsl(self.p("hue_base"), self.p("sat"), self.p("light"))
        accent = hsl((self.p("hue_base") + self.p("hue_range")) % 360, 80, 60)

        cols, rows = self.w // cell, self.h // cell
        parts = []
        for row in range(rows):
            for col in range(cols):
                x, y = col * cell, row * cell
                color = accent if rng.random() < self.p("accent_ratio") else fg
                if rng.choice([0, 1]) == 0:
                    parts.append(f'<path d="M{x},{y+r} A{r},{r} 0 0 1 {x+r},{y}" stroke="{color}" stroke-width="{sw}" fill="none"/>')
                    parts.append(f'<path d="M{x+r},{y+cell} A{r},{r} 0 0 1 {x+cell},{y+r}" stroke="{color}" stroke-width="{sw}" fill="none"/>')
                else:
                    parts.append(f'<path d="M{x+r},{y} A{r},{r} 0 0 1 {x+cell},{y+r}" stroke="{color}" stroke-width="{sw}" fill="none"/>')
                    parts.append(f'<path d="M{x},{y+r} A{r},{r} 0 0 1 {x+r},{y+cell}" stroke="{color}" stroke-width="{sw}" fill="none"/>')
        return "".join(parts)
