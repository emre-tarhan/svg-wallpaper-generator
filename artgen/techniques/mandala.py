"""Mandala — radial-symmetry decorative patterns."""

from __future__ import annotations

from ..base import Technique
from ..core import hsl
from ..registry import register


@register
class Mandala(Technique):
    slug = "mandala"
    name = "Mandala"
    description = "One wedge rotated N times around the center for radial symmetry."

    @classmethod
    def default_params(cls):
        return dict(n_slices=None, hue_base=None)

    @property
    def background(self):
        hue = self.p("hue_base") if self.p("hue_base") is not None else 0
        return hsl(hue, 20, 5)

    def generate(self):
        rng = self.rng
        cx, cy = self.w / 2, self.h / 2
        max_r = min(self.w, self.h) * 0.45
        n_slices = self.p("n_slices") or rng.choice([6, 8, 10, 12, 16])
        hue_base = self.p("hue_base") if self.p("hue_base") is not None else rng.randint(0, 360)

        elements = []
        n_rings = rng.randint(4, 8)
        for ring in range(1, n_rings + 1):
            r = (ring / n_rings) * max_r
            shape = rng.choice(["circle", "ellipse", "line", "triangle"])
            size = rng.uniform(8, 30) * (1 + ring * 0.1) * self.scale
            hue = (hue_base + ring * rng.randint(10, 40)) % 360
            color = hsl(hue, rng.randint(60, 90), rng.randint(45, 70))
            op = rng.uniform(0.6, 0.95)
            if shape == "circle":
                elements.append(("circle", cx, cy - r, size, color, op))
            elif shape == "ellipse":
                elements.append(("ellipse", cx, cy - r, size, size * 2, color, op))
            elif shape == "line":
                elements.append(("line", cx, cy - r + size, None, color, op))
            else:
                elements.append(("triangle", cx, cy - r, size, color, op))

        parts = []
        angle_step = 360.0 / n_slices
        for i in range(n_slices):
            transform = f'transform="rotate({i * angle_step:.1f},{cx},{cy})"'
            for e in elements:
                parts.append(self._render_element(e, cx, cy, transform))

        center_r = rng.uniform(10, 25) * self.scale
        center_color = hsl((hue_base + 180) % 360, 80, 60)
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{center_r:.0f}" fill="{center_color}"/>')
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{center_r * 1.8:.0f}" fill="{center_color}" opacity="0.3"/>')
        return "".join(parts)

    @staticmethod
    def _render_element(e, cx, cy, transform):
        etype = e[0]
        if etype == "circle":
            return f'<circle cx="{e[1]}" cy="{e[2]}" r="{e[3]:.1f}" fill="{e[4]}" opacity="{e[5]:.2f}" {transform}/>'
        if etype == "ellipse":
            return f'<ellipse cx="{e[1]}" cy="{e[2]}" rx="{e[3]:.1f}" ry="{e[4]:.1f}" fill="{e[5]}" opacity="{e[6]:.2f}" {transform}/>'
        if etype == "line":
            return f'<line x1="{cx}" y1="{cy}" x2="{e[1]}" y2="{e[2]}" stroke="{e[4]}" stroke-width="2" opacity="{e[5]:.2f}" {transform}/>'
        if etype == "triangle":
            ex, ey, sz = e[1], e[2], e[3]
            return f'<polygon points="{ex},{ey-sz:.1f} {ex-sz:.1f},{ey+sz:.1f} {ex+sz:.1f},{ey+sz:.1f}" fill="{e[4]}" opacity="{e[5]:.2f}" {transform}/>'
        return ""
