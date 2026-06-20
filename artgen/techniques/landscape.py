"""Procedural landscape — fractal mountains via midpoint displacement."""

from __future__ import annotations

from ..base import Technique
from ..core import hsl, svg_gradient
from ..registry import register


def _midpoint_displace(points, roughness, rng, depth=6):
    for _ in range(depth):
        new_points = []
        for i in range(len(points) - 1):
            mx = (points[i][0] + points[i + 1][0]) / 2
            my = (points[i][1] + points[i + 1][1]) / 2 + rng.uniform(-roughness, roughness)
            new_points.append(points[i])
            new_points.append((mx, my))
        new_points.append(points[-1])
        points = new_points
        roughness *= 0.55
    return points


@register
class Landscape(Technique):
    slug = "landscape"
    name = "Procedural Landscape"
    description = "Midpoint-displacement mountains with gradient sunset skies."

    @classmethod
    def default_params(cls):
        return dict(sky_warm=10, sky_cool=260, sun_hue=30, n_layers=4)

    @property
    def background(self):
        return None

    def generate(self):
        rng = self.rng
        sky_warm = self.p("sky_warm")
        sky_cool = self.p("sky_cool")

        parts = [svg_gradient("sky", [
            (0.0, hsl(sky_cool, 60, 20)),
            (0.4, hsl(sky_warm, 75, 45)),
            (0.7, hsl((sky_warm + 20) % 360, 85, 60)),
            (1.0, hsl((sky_warm + 40) % 360, 70, 70)),
        ])]
        parts.append(f'<rect width="{self.w}" height="{self.h}" fill="url(#sky)"/>')

        sun_x = rng.uniform(self.w * 0.25, self.w * 0.75)
        sun_y = self.h * rng.uniform(0.35, 0.5)
        sun_r = self.h * rng.uniform(0.055, 0.11)
        sun_color = hsl(self.p("sun_hue"), rng.randint(80, 100), rng.randint(65, 80))
        parts.append(f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{sun_r:.0f}" fill="{sun_color}" opacity="0.9"/>')
        parts.append(f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{sun_r * 1.6:.0f}" fill="{sun_color}" opacity="0.2"/>')

        for layer in range(self.p("n_layers")):
            base_y = self.h * (0.45 + layer * 0.12)
            roughness = self.h * (0.15 - layer * 0.02)
            pts = _midpoint_displace([(0, base_y), (self.w, base_y)], roughness, rng)
            poly = " ".join(f"{px:.0f},{py:.0f}" for px, py in pts)
            poly += f" {self.w:.0f},{self.h} 0,{self.h}"
            shade = 15 + layer * 12
            parts.append(f'<polygon points="{poly}" fill="{hsl(sky_cool, rng.randint(20, 45), shade)}"/>')

        return "".join(parts)
