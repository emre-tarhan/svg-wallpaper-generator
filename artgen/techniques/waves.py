"""Wave interference — overlapping concentric wave patterns from point sources."""

from __future__ import annotations

from ..base import Technique
from ..core import hsl
from ..registry import register


@register
class WaveInterference(Technique):
    slug = "waves"
    name = "Wave Interference"
    description = "Concentric rings from multiple point sources creating moiré-like interference."

    @classmethod
    def default_params(cls):
        return dict(hue_base=200, n_sources=3, wave_density=18, sat=65, light=55)

    @property
    def background(self):
        return hsl(self.p("hue_base"), 20, 8)

    def generate(self):
        rng = self.rng
        hue = self.p("hue_base")
        n_sources = self.p("n_sources")
        density = self.p("wave_density")
        sat = self.p("sat")
        light = self.p("light")

        max_dim = max(self.w, self.h)
        # Place wave sources
        sources = [(rng.uniform(self.w * 0.1, self.w * 0.9),
                     rng.uniform(self.h * 0.1, self.h * 0.9),
                     rng.randint(0, 60)) for _ in range(n_sources)]

        parts = []
        for i, (sx, sy, hue_offset) in enumerate(sources):
            h = (hue + hue_offset) % 360
            ring_spacing = max_dim / density
            n_rings = int(density * 1.2)
            for ring in range(1, n_rings + 1):
                r = ring * ring_spacing
                # Fade out with distance
                opacity = max(0.05, 0.5 * (1 - ring / n_rings))
                sw = max(0.5, 3.0 * self.scale * (1 - ring / (n_rings * 1.5)))
                parts.append(
                    f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{r:.0f}" '
                    f'fill="none" stroke="{hsl(h, sat, light)}" '
                    f'stroke-width="{sw:.1f}" opacity="{opacity:.3f}"/>'
                )
        return "".join(parts)
