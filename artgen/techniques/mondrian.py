"""Mondrian — recursive rectangle subdivision in primary colors."""

from __future__ import annotations

from ..base import Technique
from ..core import hsl
from ..registry import register


# Classic Mondrian palette (HSL approximations of his primaries)
_MONDRIAN_COLORS = [
    (0, 85, 50),     # red
    (45, 95, 55),    # yellow (ochre)
    (220, 85, 45),   # blue
]
_BG_LIGHT = (40, 15, 92)  # off-white / cream


@register
class Mondrian(Technique):
    slug = "mondrian"
    name = "Mondrian"
    description = "Recursive rectangle splitting inspired by Piet Mondrian's compositions."

    @classmethod
    def default_params(cls):
        return dict(split_chance=0.75, min_size=60, color_chance=0.30)

    @property
    def background(self):
        h, s, l = _BG_LIGHT
        return hsl(h, s, l)

    def _subdivide(self, x, y, w, h, depth=0):
        """Recursively split rectangles. Returns list of (x, y, w, h) leaf rects."""
        rng = self.rng
        min_size = self.p("min_size") * self.scale
        # Stop conditions
        if depth > 8 or (w < min_size and h < min_size) or rng.random() > self.p("split_chance"):
            return [(x, y, w, h)]

        # Prefer splitting the longer dimension
        if w > h * 1.2:
            direction = "v"
        elif h > w * 1.2:
            direction = "h"
        else:
            direction = rng.choice(["h", "v"])

        if direction == "v" and w > min_size * 2:
            split = rng.uniform(0.35, 0.65)
            sw = w * split
            return (self._subdivide(x, y, sw, h, depth + 1) +
                    self._subdivide(x + sw, y, w - sw, h, depth + 1))
        elif direction == "h" and h > min_size * 2:
            split = rng.uniform(0.35, 0.65)
            sh = h * split
            return (self._subdivide(x, y, w, sh, depth + 1) +
                    self._subdivide(x, y + sh, w, h - sh, depth + 1))
        else:
            return [(x, y, w, h)]

    def generate(self):
        rng = self.rng
        rects = self._subdivide(0, 0, self.w, self.h)
        line_w = max(3, 8 * self.scale)

        parts = []
        for rx, ry, rw, rh in rects:
            # Color some rects, leave others cream
            if rng.random() < self.p("color_chance"):
                h, s, l = rng.choice(_MONDRIAN_COLORS)
                fill = hsl(h, s, l)
            else:
                h, s, l = _BG_LIGHT
                fill = hsl(h, s, l)

            parts.append(
                f'<rect x="{rx:.0f}" y="{ry:.0f}" width="{rw:.0f}" height="{rh:.0f}" '
                f'fill="{fill}"/>'
            )
            # Black border lines
            parts.append(
                f'<rect x="{rx:.0f}" y="{ry:.0f}" width="{rw:.0f}" height="{rh:.0f}" '
                f'fill="none" stroke="hsl(0,0%,8%)" stroke-width="{line_w:.1f}"/>'
            )

        # Outer frame
        parts.append(
            f'<rect x="0" y="0" width="{self.w}" height="{self.h}" '
            f'fill="none" stroke="hsl(0,0%,8%)" stroke-width="{line_w * 1.2:.1f}"/>'
        )
        return "".join(parts)
