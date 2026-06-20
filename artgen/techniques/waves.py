"""Soft ripples — calm concentric waves from a few point sources.

Redesigned from the original 'Wave Interference': drastically fewer rings,
very low opacity per ring (they accumulate softly like light), gradient
stroke colors, and wide spacing. The result is calm and atmospheric —
like raindrops on a still pond at dusk — rather than the eye-straining
high-contrast moiré of the original.
"""

from __future__ import annotations

import math

from ..base import Technique
from ..core import hsl, svg_gradient
from ..registry import register


@register
class WaveInterference(Technique):
    slug = "waves"
    name = "Soft Ripples"
    description = "Calm concentric ripples with soft gradient strokes — atmospheric, not eye-straining."

    @classmethod
    def default_params(cls):
        return dict(hue_base=200, hue_span=40, n_sources=2,
                    n_rings=8, ring_spacing=0.12,
                    sat=55, light=55, max_opacity=0.18)

    @property
    def background(self):
        return None  # gradient is drawn in generate()

    def generate(self):
        rng = self.rng
        hue_base = self.p("hue_base")
        hue_span = self.p("hue_span")
        n_sources = self.p("n_sources")
        n_rings = self.p("n_rings")
        ring_spacing = self.p("ring_spacing")
        sat = self.p("sat")
        light = self.p("light")
        max_op = self.p("max_opacity")

        max_dim = max(self.w, self.h)

        # Soft gradient background
        parts = [svg_gradient("wbg", [
            (0.0, hsl(hue_base, 35, 5)),
            (0.5, hsl((hue_base + hue_span * 0.5) % 360, 30, 8)),
            (1.0, hsl((hue_base + hue_span) % 360, 35, 5)),
        ], x1="0", x2="1", y1="0", y2="1")]
        parts.append(f'<rect width="{self.w}" height="{self.h}" fill="url(#wbg)"/>')

        # Place sources — spread them around the canvas
        sources = []
        for i in range(n_sources):
            angle = (i / n_sources) * math.pi + rng.uniform(-0.3, 0.3)
            dist = max_dim * rng.uniform(0.15, 0.35)
            sx = self.w * 0.5 + math.cos(angle) * dist
            sy = self.h * 0.5 + math.sin(angle) * dist
            sx = max(max_dim * 0.1, min(self.w - max_dim * 0.1, sx))
            sy = max(max_dim * 0.1, min(self.h - max_dim * 0.1, sy))
            sources.append((sx, sy))

        # Draw rings — few, soft, with gradual color shift
        for si, (sx, sy) in enumerate(sources):
            source_hue = (hue_base + si * hue_span / max(n_sources, 1)) % 360
            spacing = max_dim * ring_spacing

            for ring in range(1, n_rings + 1):
                r = ring * spacing
                t = ring / n_rings
                # Opacity fades out — very soft
                opacity = max_op * (1 - t * 0.7)
                # Hue shifts slightly per ring
                ring_hue = (source_hue + ring * 5) % 360
                sw = max(0.8, (3.0 - t * 1.5)) * self.scale

                parts.append(
                    f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{r:.0f}" '
                    f'fill="none" stroke="{hsl(ring_hue, sat, light)}" '
                    f'stroke-width="{sw:.1f}" opacity="{opacity:.3f}"/>'
                )

            # Soft glow at source center
            glow_r = spacing * 0.5
            glow_col = hsl(source_hue, sat, min(75, light + 20))
            parts.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{glow_r:.0f}" fill="{glow_col}" opacity="0.08"/>')
            parts.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{glow_r * 0.4:.0f}" fill="{glow_col}" opacity="0.12"/>')

        return "".join(parts)
