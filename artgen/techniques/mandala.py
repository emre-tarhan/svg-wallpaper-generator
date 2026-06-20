"""Mandala — radial-symmetry decorative patterns.

Improvements over v1:
  - More rings (6-12) with varied element types per ring
  - Connecting arcs between rings create flowing structure
  - Concentric outline circles as framing elements
  - Each ring has a consistent element type (not random per element)
  - Hue gradient across rings is smoother and more deliberate
  - Alternating stroke/fill rings create visual rhythm
"""

from __future__ import annotations

import math

from ..base import Technique
from ..core import hsl
from ..registry import register


@register
class Mandala(Technique):
    slug = "mandala"
    name = "Mandala"
    description = "Radial-symmetry mandala with multiple rings, connecting arcs, and concentric frames."

    @classmethod
    def default_params(cls):
        return dict(hue_base=None, n_slices=None)

    @property
    def background(self):
        hue = self.p("hue_base") if self.p("hue_base") is not None else 0
        return hsl(hue, 20, 5)

    def generate(self):
        rng = self.rng
        cx, cy = self.w / 2, self.h / 2
        max_r = min(self.w, self.h) * 0.45
        n_slices = self.p("n_slices") or rng.choice([8, 10, 12, 12, 16])
        hue_base = self.p("hue_base") if self.p("hue_base") is not None else rng.randint(0, 360)

        # Concentric framing circles (thin, subtle)
        frame_parts = []
        n_frames = rng.randint(2, 4)
        for fi in range(n_frames):
            fr = max_r * (0.3 + fi * 0.22)
            frame_hue = (hue_base + fi * 15) % 360
            frame_parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="{fr:.0f}" fill="none" '
                f'stroke="{hsl(frame_hue, 30, 25)}" stroke-width="{1.5 * self.scale:.1f}" '
                f'opacity="0.4"/>'
            )

        # Design one wedge
        wedge = []  # list of SVG strings (will be rotated)
        n_rings = rng.randint(6, 10)
        angle_step = 360.0 / n_slices

        for ring in range(1, n_rings + 1):
            r = (ring / n_rings) * max_r
            # Smooth hue gradient across rings
            hue = (hue_base + ring * (180 / n_rings)) % 360
            sat = rng.randint(55, 85)
            light = rng.randint(45, 68)
            color = hsl(hue, sat, light)
            color_light = hsl(hue, sat * 0.7, min(85, light + 20))

            # Element size scales with ring radius
            elem_size = rng.uniform(6, 18) * self.scale * (0.5 + ring / n_rings * 0.8)

            # Alternate between filled and stroked rings for visual rhythm
            use_fill = ring % 2 == 0
            opacity = rng.uniform(0.55, 0.85)

            shape = rng.choice(["circle", "petal", "diamond", "bar"])
            half_slice = math.radians(angle_step / 2)

            for i in range(n_slices):
                angle = math.radians(i * angle_step) - math.pi / 2
                # Position the element on the ring
                ex = cx + math.cos(angle) * r
                ey = cy + math.sin(angle) * r

                if shape == "circle":
                    if use_fill:
                        wedge.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{elem_size:.1f}" fill="{color}" opacity="{opacity:.2f}"/>')
                    else:
                        wedge.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{elem_size:.1f}" fill="none" stroke="{color}" stroke-width="{2 * self.scale:.1f}" opacity="{opacity:.2f}"/>')

                elif shape == "petal":
                    # Petal: a small ellipse oriented radially
                    rx = elem_size * 0.5
                    ry = elem_size * 1.2
                    angle_deg = i * angle_step
                    wedge.append(
                        f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                        f'fill="{color}" opacity="{opacity:.2f}" '
                        f'transform="rotate({angle_deg:.1f},{ex:.1f},{ey:.1f})"/>'
                    )

                elif shape == "diamond":
                    # Diamond (rotated square)
                    s = elem_size
                    pts = f"{ex:.1f},{ey-s:.1f} {ex+s:.1f},{ey:.1f} {ex:.1f},{ey+s:.1f} {ex-s:.1f},{ey:.1f}"
                    if use_fill:
                        wedge.append(f'<polygon points="{pts}" fill="{color}" opacity="{opacity:.2f}"/>')
                    else:
                        wedge.append(f'<polygon points="{pts}" fill="none" stroke="{color}" stroke-width="{2 * self.scale:.1f}" opacity="{opacity:.2f}"/>')

                elif shape == "bar":
                    # Bar: a line from the ring toward the center or outward
                    inner_r = r - elem_size
                    outer_r = r + elem_size * 0.3
                    ix = cx + math.cos(angle) * inner_r
                    iy = cy + math.sin(angle) * inner_r
                    ox = cx + math.cos(angle) * outer_r
                    oy = cy + math.sin(angle) * outer_r
                    wedge.append(
                        f'<line x1="{ix:.1f}" y1="{iy:.1f}" x2="{ox:.1f}" y2="{oy:.1f}" '
                        f'stroke="{color}" stroke-width="{elem_size * 0.4:.1f}" opacity="{opacity:.2f}" stroke-linecap="round"/>'
                    )

            # Connecting arcs between this ring and the next
            if ring < n_rings and rng.random() < 0.4:
                next_r = ((ring + 1) / n_rings) * max_r
                arc_r = (r + next_r) / 2
                for i in range(n_slices):
                    angle = math.radians(i * angle_step + angle_step / 2) - math.pi / 2
                    ax = cx + math.cos(angle) * arc_r
                    ay = cy + math.sin(angle) * arc_r
                    wedge.append(
                        f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{elem_size * 0.3:.1f}" '
                        f'fill="{color_light}" opacity="0.4"/>'
                    )

        # Center ornament
        center_r = rng.uniform(12, 28) * self.scale
        center_hue = (hue_base + 180) % 360
        center_color = hsl(center_hue, 75, 60)
        center_parts = [
            f'<circle cx="{cx}" cy="{cy}" r="{center_r * 2.2:.0f}" fill="{center_color}" opacity="0.1"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{center_r * 1.5:.0f}" fill="{center_color}" opacity="0.2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{center_r:.0f}" fill="{center_color}"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{center_r * 0.5:.0f}" fill="{hsl(center_hue, 40, 85)}"/>',
        ]

        # Assemble: frames first (behind), then wedge elements, then center
        return "".join(frame_parts) + "".join(wedge) + "".join(center_parts)
