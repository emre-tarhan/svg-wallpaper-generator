"""Circle packing — tangent circles filling space without overlap."""

from __future__ import annotations

import math

from ..base import Technique
from ..core import hsl
from ..registry import register


@register
class CirclePacking(Technique):
    slug = "circles"
    name = "Circle Packing"
    description = "Non-overlapping circles of decreasing size filling the canvas."

    @classmethod
    def default_params(cls):
        return dict(hue_base=15, sat_range=(60, 85), light_range=(45, 70),
                    min_radius=8, max_radius=80, fill_ratio=0.85)

    @property
    def background(self):
        return hsl(self.p("hue_base"), 15, 10)

    def generate(self):
        rng = self.rng
        hue = self.p("hue_base")
        s_lo, s_hi = self.p("sat_range")
        l_lo, l_hi = self.p("light_range")
        min_r = self.p("min_radius") * self.scale
        max_r = self.p("max_radius") * self.scale
        fill_ratio = self.p("fill_ratio")

        margin = max_r
        placed = []  # (cx, cy, r)
        # Try sizes from large to small; large circles first, then fill gaps.
        # Generate a queue of target radii with decreasing sizes.
        n_sizes = 40
        for size_step in range(n_sizes):
            t = size_step / n_sizes
            r = max_r * (1 - t * 0.85)  # gradually smaller
            r = max(r, min_r)
            attempts = int(150 * (1 + t * 2))  # more attempts for smaller circles
            for _ in range(attempts):
                cx = rng.uniform(margin, self.w - margin)
                cy = rng.uniform(margin, self.h - margin)
                # Check overlap
                ok = True
                for px, py, pr in placed:
                    dx, dy = cx - px, cy - py
                    dist_sq = dx * dx + dy * dy
                    min_dist = r + pr + 2  # 2px gap
                    if dist_sq < min_dist * min_dist:
                        ok = False
                        break
                if ok:
                    # Check bounds
                    if cx - r < 0 or cx + r > self.w or cy - r < 0 or cy + r > self.h:
                        ok = False
                if ok:
                    placed.append((cx, cy, r))
                    break

        # Render
        parts = []
        for cx, cy, r in placed:
            h = (hue + rng.randint(-20, 40)) % 360
            s = rng.randint(s_lo, s_hi)
            l = rng.randint(l_lo, l_hi)
            if rng.random() < fill_ratio:
                parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{hsl(h, s, l)}"/>')
            else:
                parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{hsl(h, s, l)}" stroke-width="{2 * self.scale:.1f}"/>')
        return "".join(parts)
