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

add_preset("circles", "Coral Reef", hue_base=15, sat_range=(60, 85), light_range=(45, 70), min_radius=8, max_radius=80, fill_ratio=0.85)
add_preset("circles", "Forest Canopy", hue_base=120, sat_range=(40, 70), light_range=(30, 60), min_radius=5, max_radius=60, fill_ratio=0.75)
add_preset("circles", "Northern Lights", hue_base=180, sat_range=(55, 90), light_range=(50, 75), min_radius=10, max_radius=100, fill_ratio=0.90)

add_preset("waves", "Ripple Pond", hue_base=200, n_sources=3, wave_density=18, sat=65, light=55)
add_preset("waves", "Heat Shimmer", hue_base=25, n_sources=5, wave_density=25, sat=70, light=50)
add_preset("waves", "Radio Static", hue_base=280, n_sources=7, wave_density=35, sat=60, light=45)

add_preset("lsystem", "Autumn Branch", hue_trunk=25, hue_leaf=45, iterations=4, angle=22.5, rules="plant")
add_preset("lsystem", "Winter Skeleton", hue_trunk=200, hue_leaf=220, iterations=5, angle=25.7, rules="plant")
add_preset("lsystem", "Dragon Curve", hue_trunk=170, hue_leaf=190, iterations=12, angle=90, rules="dragon")

add_preset("mondrian", "Composition I", split_chance=0.75, min_size=60, color_chance=0.30)
add_preset("mondrian", "Bold Blocks", split_chance=0.85, min_size=80, color_chance=0.45)
add_preset("mondrian", "Quiet Grid", split_chance=0.60, min_size=100, color_chance=0.15)
