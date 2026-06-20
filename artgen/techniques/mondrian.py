"""Mondrian — recursive rectangle subdivision inspired by Piet Mondrian.

Key improvements over naive approaches:
  - Golden-ratio split ratios (not uniform random) for natural composition
  - Uneven recursion: large blocks stay large, creating visual hierarchy
  - Sparse color: only 2-4 colored blocks per piece (most stay white)
  - Accurate palette: pure primaries at the right HSL values
  - Variable line weight for organic feel
"""

from __future__ import annotations

from ..base import Technique
from ..core import hsl
from ..registry import register

# Accurate Mondrian palette — matched to actual paintings, not guessed HSL.
_MONDRIAN_PALETTE = [
    (355, 78, 47),   # red:    #D13C2A
    (48,  90, 56),   # yellow: #EFC70F
    (220, 68, 36),   # blue:   #1D3FA8
]
_BG_CREAM = (42, 10, 93)   # off-white paper tone
_LINE_DARK = (30, 8, 11)   # warm near-black (not pure #000)

# Golden ratio split point (0.382 / 0.618) — produces organic composition
_PHI = 0.382


@register
class Mondrian(Technique):
    slug = "mondrian"
    name = "Mondrian"
    description = "Recursive rectangle splitting with golden-ratio proportions and primary colors."

    @classmethod
    def default_params(cls):
        return dict(max_depth=5, min_size=80, color_ratio=0.18, line_weight=8)

    @property
    def background(self):
        h, s, l = _BG_CREAM
        return hsl(h, s, l)

    def _subdivide(self, x, y, w, h, depth=0):
        """Split rectangles using golden-ratio proportions.

        Unlike uniform splitting, this alternates which side gets the larger
        piece, creating the uneven but balanced composition Mondrian is known for.
        """
        rng = self.rng
        min_size = self.p("min_size") * self.scale
        max_depth = self.p("max_depth")

        # Stop if too small or deep enough
        too_small = w < min_size * 1.5 and h < min_size * 1.5
        if depth >= max_depth or too_small:
            return [(x, y, w, h)]

        # Probability of splitting decreases with depth (large blocks stay large)
        split_prob = 0.92 - depth * 0.10
        if rng.random() > split_prob:
            return [(x, y, w, h)]

        # Choose split direction — prefer the longer dimension
        if w > h * 1.3:
            direction = "v"
        elif h > w * 1.3:
            direction = "h"
        else:
            direction = rng.choice(["h", "v"])

        # Golden-ratio split with slight randomization
        ratio = _PHI + rng.uniform(-0.05, 0.05)
        # Randomly decide which side gets the larger piece
        if rng.random() < 0.5:
            ratio = 1.0 - ratio

        if direction == "v" and w > min_size * 2:
            split = w * ratio
            return (self._subdivide(x, y, split, h, depth + 1) +
                    self._subdivide(x + split, y, w - split, h, depth + 1))
        elif direction == "h" and h > min_size * 2:
            split = h * ratio
            return (self._subdivide(x, y, w, split, depth + 1) +
                    self._subdivide(x, y + split, w, h - split, depth + 1))
        else:
            return [(x, y, w, h)]

    def generate(self):
        rng = self.rng
        rects = self._subdivide(0, 0, self.w, self.h)

        # Choose which rects get colored — pick a few large ones, not random
        # Sort by area descending, color the largest ones with probability
        rect_areas = [(i, rw * rh) for i, (_, _, rw, rh) in enumerate(rects)]
        rect_areas.sort(key=lambda t: -t[1])

        n_colored = max(1, int(len(rects) * self.p("color_ratio")))
        colored_indices = set()
        for i, _ in rect_areas[:n_colored * 3]:
            if len(colored_indices) >= n_colored:
                break
            if rng.random() < 0.4:
                colored_indices.add(i)

        base_lw = self.p("line_weight") * self.scale

        parts = []
        for i, (rx, ry, rw, rh) in enumerate(rects):
            # Fill
            if i in colored_indices:
                h, s, l = rng.choice(_MONDRIAN_PALETTE)
                fill = hsl(h, s, l)
            else:
                h, s, l = _BG_CREAM
                fill = hsl(h, s, l)

            parts.append(
                f'<rect x="{rx:.0f}" y="{ry:.0f}" width="{rw:.0f}" height="{rh:.0f}" '
                f'fill="{fill}"/>'
            )

            # Slightly variable line weight for organic feel
            lw = base_lw * rng.uniform(0.85, 1.15)
            parts.append(
                f'<rect x="{rx:.0f}" y="{ry:.0f}" width="{rw:.0f}" height="{rh:.0f}" '
                f'fill="none" stroke="{hsl(*_LINE_DARK)}" stroke-width="{lw:.1f}"/>'
            )

        # Bold outer frame
        parts.append(
            f'<rect x="0" y="0" width="{self.w}" height="{self.h}" '
            f'fill="none" stroke="{hsl(*_LINE_DARK)}" stroke-width="{base_lw * 1.3:.1f}"/>'
        )
        return "".join(parts)
