"""Bokeh field — soft, atmospheric circles with position-based color.

Instead of random colors per circle, the hue shifts gradually across the
canvas, creating a cohesive color flow. Circles have layered fills for a
soft bokeh/blur effect — like distant lights through frosted glass.
Designed to work as a calm, non-distracting wallpaper.
"""

from __future__ import annotations

from ..base import Technique
from ..core import hsl, svg_gradient
from ..registry import register


@register
class CirclePacking(Technique):
    slug = "circles"
    name = "Bokeh Field"
    description = "Soft glowing circles with position-based color gradient — calm bokeh wallpaper."

    @classmethod
    def default_params(cls):
        return dict(hue_start=20, hue_span=40, sat=65,
                    min_radius=12, max_radius=90, gap=4, gradient_bg=True)

    @property
    def background(self):
        if self.p("gradient_bg"):
            return None
        return hsl(self.p("hue_start"), 20, 8)

    def generate(self):
        rng = self.rng
        hue_start = self.p("hue_start")
        hue_span = self.p("hue_span")
        sat = self.p("sat")
        min_r = self.p("min_radius") * self.scale
        max_r = self.p("max_radius") * self.scale
        gap = self.p("gap")

        parts = []

        # Gradient background
        if self.p("gradient_bg"):
            parts.append(svg_gradient("bg", [
                (0.0, hsl(hue_start, 25, 5)),
                (0.5, hsl((hue_start + hue_span * 0.5) % 360, 30, 8)),
                (1.0, hsl((hue_start + hue_span) % 360, 25, 5)),
            ], x1="0", x2="1", y1="0", y2="1"))
            parts.append(f'<rect width="{self.w}" height="{self.h}" fill="url(#bg)"/>')

        # Pack circles from large to small
        placed = []
        n_sizes = 30
        for size_step in range(n_sizes):
            t = size_step / n_sizes
            r = max(max_r * (1 - t * 0.88), min_r)
            attempts = int(120 * (1 + t * 3))
            for _ in range(attempts):
                cx = rng.uniform(r, self.w - r)
                cy = rng.uniform(r, self.h - r)
                ok = True
                for px, py, pr in placed:
                    dx, dy = cx - px, cy - py
                    dist_sq = dx * dx + dy * dy
                    min_dist = r + pr + gap
                    if dist_sq < min_dist * min_dist:
                        ok = False
                        break
                if ok:
                    placed.append((cx, cy, r))
                    break

        # Render circles with position-based hue (flows diagonally across canvas)
        for cx, cy, r in placed:
            pos_t = (cx / self.w * 0.6 + cy / self.h * 0.4)
            hue = (hue_start + pos_t * hue_span) % 360
            light = 50 + (r / max_r) * 20

            base_color = hsl(hue, sat, light)
            highlight = hsl(hue, sat * 0.5, min(88, light + 28))
            opacity = rng.uniform(0.40, 0.70)

            # Layered fill: base circle + inner highlight = soft bokeh glow
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" '
                f'fill="{base_color}" opacity="{opacity:.2f}"/>'
            )
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.65:.1f}" '
                f'fill="{highlight}" opacity="{opacity * 0.35:.2f}"/>'
            )

        return "".join(parts)
