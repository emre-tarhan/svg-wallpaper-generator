"""L-System branching — fractal networks via string rewriting + turtle graphics.

Three modes:
  - "network": Multiple sources grow from the bottom edge, branches spread
    to fill the canvas like a river delta or neural network. Color is
    position-based (hue shifts left→right). Designed for wallpaper use.
  - "plant": Classic single tree from bottom center with leaves at tips.
  - "fractal": Geometric fractals (dragon curve, koch snowflake).
"""

from __future__ import annotations

import math

from ..base import Technique
from ..core import hsl
from ..registry import register


_RULESETS = {
    "plant": {
        "axiom": "F",
        "rules": {"F": "FF+[+F-F-F]-[-F+F+F]"},
    },
    "dragon": {
        "axiom": "FX",
        "rules": {"X": "X+YF+", "Y": "-FX-Y"},
    },
    "koch": {
        "axiom": "F",
        "rules": {"F": "F+F-F-F+F"},
    },
}


def _expand(axiom: str, rules: dict, iterations: int, max_len: int = 500000) -> str:
    """Expand an L-system string, with a safety cap on output length."""
    s = axiom
    for _ in range(iterations):
        s = "".join(rules.get(c, c) for c in s)
        if len(s) > max_len:
            break
    return s[:max_len]


def _turtle_to_lines(expanded, x, y, heading, step, angle_rad, depth_scale=0.82):
    """Run turtle graphics on an expanded L-system string. Returns list of segments."""
    stack = []
    lines = []
    depth = 0
    for char in expanded:
        if char == "F":
            nx = x + math.cos(heading) * step
            ny = y + math.sin(heading) * step
            lines.append((x, y, nx, ny, depth, step))
            x, y = nx, ny
        elif char == "+":
            heading += angle_rad
        elif char == "-":
            heading -= angle_rad
        elif char == "[":
            stack.append((x, y, heading, depth, step))
            depth += 1
            step *= depth_scale
        elif char == "]":
            if stack:
                x, y, heading, depth, step = stack.pop()
    return lines


@register
class LSystemTree(Technique):
    slug = "lsystem"
    name = "L-System Branching"
    description = "Fractal branching networks — river deltas, neural webs, or classic trees."

    @classmethod
    def default_params(cls):
        return dict(hue_start=30, hue_span=40, mode="network",
                    iterations=4, angle=25.0, n_sources=7)

    @property
    def background(self):
        hue = self.p("hue_start")
        return hsl(hue, 20, 5)

    def generate(self):
        rng = self.rng
        mode = self.p("mode")
        hue_start = self.p("hue_start")
        hue_span = self.p("hue_span")
        angle_rad = math.radians(self.p("angle"))

        if mode == "fractal":
            return self._render_fractal(rng, angle_rad, hue_start)
        elif mode == "plant":
            return self._render_plant(rng, angle_rad, hue_start, hue_span)
        else:
            return self._render_network(rng, angle_rad, hue_start, hue_span)

    def _render_network(self, rng, angle_rad, hue_start, hue_span):
        """Multiple sources growing from the bottom edge, filling the canvas."""
        rs = _RULESETS["plant"]
        expanded = _expand(rs["axiom"], rs["rules"], self.p("iterations"))

        n_sources = self.p("n_sources")
        # Distribute sources along the bottom edge
        margin = self.w * 0.08
        base_step = self.h * 0.08

        all_lines = []
        for i in range(n_sources):
            # Spread sources across the width
            if n_sources == 1:
                sx = self.w / 2
            else:
                sx = margin + (self.w - 2 * margin) * (i / (n_sources - 1))
            sx += rng.uniform(-self.w * 0.03, self.w * 0.03)
            sy = self.h * rng.uniform(0.92, 0.98)

            # Vary the initial heading slightly so branches interleave
            heading = -math.pi / 2 + rng.uniform(-0.4, 0.4)
            # Slightly different step per source for organic variety
            step = base_step * rng.uniform(0.85, 1.15)

            lines = _turtle_to_lines(expanded, sx, sy, heading, step, angle_rad)
            all_lines.extend(lines)

        # Render — position-based color (hue flows left → right)
        parts = []
        for x1, y1, x2, y2, depth, step in all_lines:
            # Color based on x-position
            pos_t = x2 / self.w
            hue = (hue_start + pos_t * hue_span) % 360
            # Deeper branches = thinner, slightly lighter
            light = 45 + depth * 4
            sw = max(0.5, 5.5 * self.scale * (0.78 ** depth))
            opacity = max(0.35, 0.9 - depth * 0.08)

            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{hsl(hue, 55, light)}" stroke-width="{sw:.1f}" '
                f'opacity="{opacity:.2f}" stroke-linecap="round"/>'
            )

        # Add subtle dots at branch tips (deepest segments)
        if all_lines:
            max_depth = max(d for _, _, _, _, d, _ in all_lines)
            for x1, y1, x2, y2, d, _ in all_lines:
                if d >= max_depth - 1:
                    pos_t = x2 / self.w
                    hue = (hue_start + pos_t * hue_span) % 360
                    dot_r = rng.uniform(1.5, 3.5) * self.scale
                    parts.append(
                        f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{dot_r:.1f}" '
                        f'fill="{hsl(hue, 50, 65)}" opacity="0.5"/>'
                    )

        return "".join(parts)

    def _render_plant(self, rng, angle_rad, hue_trunk, hue_leaf):
        """Single tree from bottom center with leaves at tips."""
        rs = _RULESETS["plant"]
        expanded = _expand(rs["axiom"], rs["rules"], self.p("iterations"))

        x, y = self.w / 2, self.h * 0.95
        heading = -math.pi / 2
        step = self.h * 0.12

        lines = _turtle_to_lines(expanded, x, y, heading, step, angle_rad)

        parts = []
        max_depth = max((d for _, _, _, _, d, _ in lines), default=0)
        for x1, y1, x2, y2, d, _ in lines:
            t = min(d / max(max_depth, 1), 1.0)
            hue = hue_trunk + (hue_leaf - hue_trunk) * t
            sw = max(0.8, 8 * self.scale * (0.85 ** d))
            col = hsl(hue % 360, rng.randint(50, 75), rng.randint(35, 55))
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>'
            )
            if d >= max_depth - 1:
                leaf_r = rng.uniform(2, 5) * self.scale
                leaf_col = hsl(hue_leaf + rng.randint(-10, 25), 65, rng.randint(50, 70))
                parts.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{leaf_r:.1f}" fill="{leaf_col}" opacity="0.65"/>')

        return "".join(parts)

    def _render_fractal(self, rng, angle_rad, hue):
        """Geometric fractal (dragon, koch)."""
        ruleset_name = self.p("rules") if "rules" in self.params else "dragon"
        rs = _RULESETS.get(ruleset_name, _RULESETS["dragon"])
        expanded = _expand(rs["axiom"], rs["rules"], self.p("iterations"))

        f_count = expanded.count("F")
        step = min(self.w, self.h) * 0.8 / max(f_count ** 0.5, 1)

        x, y = self.w / 2, self.h / 2
        heading = 0
        lines = _turtle_to_lines(expanded, x, y, heading, step, angle_rad, depth_scale=1.0)

        parts = []
        sw = max(0.5, 2.5 * self.scale)
        for x1, y1, x2, y2, d, _ in lines:
            # Position-based hue
            pos_t = (x2 + y2) / (self.w + self.h)
            h = (hue + pos_t * 40) % 360
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{hsl(h, 60, 55)}" stroke-width="{sw:.1f}" stroke-linecap="round"/>'
            )
        return "".join(parts)
