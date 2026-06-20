"""Flow field — particles drifting through a trigonometric noise field."""

from __future__ import annotations

import math

from ..base import Technique
from ..core import hsl
from ..registry import register


@register
class FlowField(Technique):
    slug = "flowfield"
    name = "Flow Field"
    description = "Particles traced through a sine/cosine vector field — organic, liquid texture."

    @classmethod
    def default_params(cls):
        return dict(hue_base=25, sat_range=(55, 85), light_range=(45, 75),
                    density=1800, angle_mult=3.0, noise_scale=0.005)

    @property
    def background(self):
        return hsl(self.p("hue_base"), 30, 6)

    def generate(self):
        rng = self.rng
        hue = self.p("hue_base")
        s_lo, s_hi = self.p("sat_range")
        l_lo, l_hi = self.p("light_range")
        noise_scale = self.p("noise_scale")
        angle_mult = self.p("angle_mult")

        area_ratio = (self.w * self.h) / (1000.0 * 700.0)
        n_particles = int(self.p("density") * area_ratio)
        step = 4.5 * self.scale
        max_steps = 80

        parts = []
        for _ in range(n_particles):
            x, y = rng.uniform(0, self.w), rng.uniform(0, self.h)
            color = hsl((hue + rng.randint(-30, 30)) % 360,
                        rng.randint(s_lo, s_hi), rng.randint(l_lo, l_hi))
            opacity = rng.uniform(0.15, 0.5)
            sw = rng.uniform(0.4, 1.5) * self.scale
            pts = []
            for _ in range(max_steps):
                if not (0 <= x <= self.w and 0 <= y <= self.h):
                    break
                angle = (
                    math.sin(x * noise_scale) * math.cos(y * noise_scale * 1.3)
                    + math.sin((x + y) * noise_scale * 0.7)
                ) * math.pi * angle_mult
                x += math.cos(angle) * step
                y += math.sin(angle) * step
                pts.append((x, y))
            if len(pts) > 2:
                d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
                parts.append(
                    f'<path d="{d}" stroke="{color}" stroke-width="{sw:.2f}" '
                    f'fill="none" opacity="{opacity:.2f}" stroke-linecap="round"/>'
                )
        return "".join(parts)
