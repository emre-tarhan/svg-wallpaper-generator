"""
Technique registry and preset catalog.

Techniques register themselves via the ``@register`` decorator. Presets are
curated parameter sets — each technique can have multiple named presets that
produce different visual styles.
"""

from __future__ import annotations

from .base import Technique

# slug → Technique subclass
REGISTRY: dict[str, type[Technique]] = {}

# slug → list of preset dicts (each has a "name" key + technique params)
PRESETS: dict[str, list[dict]] = {}


def register(cls: type[Technique]) -> type[Technique]:
    """Register a technique class. Used as a decorator."""
    REGISTRY[cls.slug] = cls
    if cls.slug not in PRESETS:
        PRESETS[cls.slug] = []
    return cls


def add_preset(slug: str, name: str, **params) -> None:
    """Add a curated preset for a technique."""
    PRESETS.setdefault(slug, []).append({"name": name, **params})


def get_technique(slug: str) -> type[Technique] | None:
    """Look up a technique class by slug."""
    return REGISTRY.get(slug)


def list_techniques() -> list[str]:
    """Return all registered technique slugs."""
    return sorted(REGISTRY.keys())


# Import all technique modules so they self-register.
# This must come after register() is defined.
from .techniques import truchet, flowfield, landscape, mandala  # noqa: E402,F401
from .techniques import circles, waves, lsystem, mondrian  # noqa: E402,F401

# ── Curated presets ──────────────────────────────────────────

add_preset("truchet", "Navy & Gold", hue_base=220, hue_range=40, sat=70, light=60, cell_size=50, stroke_width=5, accent_ratio=0.15)
add_preset("truchet", "Graphite Minimal", hue_base=0, hue_range=0, sat=5, light=70, cell_size=60, stroke_width=3, accent_ratio=0.30)
add_preset("truchet", "Turquoise Flow", hue_base=170, hue_range=60, sat=80, light=55, cell_size=40, stroke_width=6, accent_ratio=0.20)

add_preset("flowfield", "Sunrise", hue_base=25, sat_range=(55, 85), light_range=(45, 75), density=1800, angle_mult=3.0, noise_scale=0.005)
add_preset("flowfield", "Deep Sea", hue_base=190, sat_range=(50, 80), light_range=(30, 60), density=2000, angle_mult=2.5, noise_scale=0.004)
add_preset("flowfield", "Purple Mist", hue_base=280, sat_range=(40, 70), light_range=(50, 80), density=1500, angle_mult=4.0, noise_scale=0.006)

add_preset("landscape", "Crimson Dusk", sky_warm=10, sky_cool=260, sun_hue=30, n_layers=4)
add_preset("landscape", "Polar Night", sky_warm=200, sky_cool=220, sun_hue=50, n_layers=5)
add_preset("landscape", "Desert Mirage", sky_warm=35, sky_cool=300, sun_hue=45, n_layers=3)

add_preset("mandala", "Saffron", hue_base=35)
add_preset("mandala", "Indigo", hue_base=240)
add_preset("mandala", "Emerald", hue_base=150)

add_preset("circles", "Amber Glow", hue_start=30, hue_span=25, sat=70, min_radius=14, max_radius=95, gap=4, gradient_bg=True)
add_preset("circles", "Deep Ocean", hue_start=190, hue_span=40, sat=60, min_radius=10, max_radius=80, gap=3, gradient_bg=True)
add_preset("circles", "Sakura Drift", hue_start=330, hue_span=30, sat=55, min_radius=16, max_radius=100, gap=5, gradient_bg=True)

add_preset("waves", "Morning Calm", hue_base=200, hue_span=30, n_sources=2, n_rings=7, ring_spacing=0.14, sat=50, light=60, max_opacity=0.16)
add_preset("waves", "Midnight Pond", hue_base=230, hue_span=20, n_sources=2, n_rings=6, ring_spacing=0.15, sat=45, light=45, max_opacity=0.14)
add_preset("waves", "Golden Hour", hue_base=25, hue_span=35, n_sources=3, n_rings=8, ring_spacing=0.12, sat=55, light=58, max_opacity=0.18)

add_preset("lsystem", "River Delta", hue_start=30, hue_span=30, mode="network", iterations=4, angle=25.0, n_sources=7)
add_preset("lsystem", "Neural Web", hue_start=260, hue_span=40, mode="network", iterations=4, angle=20.0, n_sources=12)
add_preset("lsystem", "Ancient Oak", hue_start=25, hue_span=20, mode="plant", iterations=4, angle=22.5, n_sources=1)

add_preset("mondrian", "Composition VIII", max_depth=5, min_size=80, color_ratio=0.15, line_weight=8)
add_preset("mondrian", "Broadway Boogie", max_depth=6, min_size=50, color_ratio=0.30, line_weight=6)
add_preset("mondrian", "Quiet Studies", max_depth=4, min_size=120, color_ratio=0.10, line_weight=10)
