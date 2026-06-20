# 🎨 svg-wallpaper-generator

<p align="center">
  <img src="examples/flowfield_2_deep_sea.png" width="720" alt="Flow Field — Deep Sea">
</p>

A dependency-free procedural art generator with **eight generative techniques**, curated color palettes, and resolution presets from preview to 4K. Produces both **vector SVG** and **raster PNG** output — all from pure Python with **zero external dependencies**.

```bash
# 2K wallpapers as PNG — ready for your desktop
python artgen.py --wallpaper --gallery --png
```

---

## Gallery

All examples below were generated with `--seed 42`. Different seeds produce completely different artwork.

### 🌀 Truchet Mosaic
*Grid tiles with randomized arc orientations forming flowing curves and loops.*
<p>
  <img src="examples/truchet_1_navy_ve_gold.png" width="280" alt="Navy & Gold">
</p>

### 🌊 Flow Field
*Thousands of particles drifting through a trigonometric noise field.*
<p>
  <img src="examples/flowfield_2_deep_sea.png" width="280" alt="Deep Sea">
</p>

### 🏔️ Procedural Landscape
*Fractal midpoint-displacement mountains with gradient sunset skies.*
<p>
  <img src="examples/landscape_1_crimson_dusk.png" width="280" alt="Crimson Dusk">
</p>

### 🔆 Mandala
*Radial-symmetry mandala with multiple rings, connecting arcs, and concentric frames.*
<p>
  <img src="examples/mandala_2_indigo.png" width="280" alt="Indigo">
</p>

### 🔵 Bokeh Field
*Soft glowing circles with position-based color gradient — calm, atmospheric.*
<p>
  <img src="examples/circles_1_amber_glow.png" width="280" alt="Amber Glow">
</p>

### 〰️ Soft Ripples
*Calm concentric ripples with soft gradient strokes — like raindrops on a still pond.*
<p>
  <img src="examples/waves_3_golden_hour.png" width="280" alt="Golden Hour">
</p>

### 🌳 L-System Branching
*Fractal branching networks — river deltas, neural webs, or classic trees.*
<p>
  <img src="examples/lsystem_1_river_delta.png" width="280" alt="River Delta">
</p>

### 🎨 Mondrian
*Recursive rectangle splitting with golden-ratio proportions and primary colors.*
<p>
  <img src="examples/mondrian_2_broadway_boogie.png" width="280" alt="Broadway Boogie">
</p>

---

## Quick start

```bash
# Full gallery: 8 techniques × 3 presets = 24 pieces, 2K + PNG
python artgen.py --wallpaper --gallery --png

# SVG only (fast, no PNG conversion)
python artgen.py --gallery

# Single technique
python artgen.py --technique circles --png

# List all techniques and presets
python artgen.py --list

# Open the gallery exhibition page
xdg-open output/gallery_*/index.html   # Linux
open output/gallery_*/index.html       # macOS
```

## Usage

```
python artgen.py [options]

Options:
  --seed SEED         Random seed for reproducible output
  --gallery           Render all techniques with curated presets (24 pieces)
  --all               Render one piece per technique with random params
  --technique SLUG    Render a single technique (use --list for slugs)
  --list              List all techniques and presets, then exit
  --res RES           preview · square · 1080p · 2k · 4k
  --wallpaper         Shortcut for --res 2k (2560×1440)
  --png               Also export PNG (auto-detects converter)
  --out DIR           Output directory (default: output)
```

### Examples

```bash
# 2K wallpapers as PNG — ready to use on your desktop
python artgen.py --wallpaper --gallery --png

# Reproducible run with a known seed
python artgen.py --wallpaper --gallery --png --seed 42

# 4K PNG output
python artgen.py --res 4k --gallery --png

# Just one technique, preview size
python artgen.py --technique lsystem --res square

# Quick SVG-only preview (no PNG)
python artgen.py --gallery
```

## How seeds work

The `--seed` parameter works like a Minecraft seed: **the same number always produces the same artwork**, pixel-for-pixel. This lets you reproduce a piece you liked, share a cool result by sending the seed number, or explore new compositions by trying different numbers.

## Architecture

The project is structured as a Python package for extensibility:

```
svg-wallpaper-generator/
├── artgen.py              # CLI entry point
├── artgen/
│   ├── __init__.py        # public API
│   ├── core.py            # SVG primitives, color, PNG rasterization
│   ├── base.py            # Technique base class
│   ├── registry.py        # technique registry + curated presets
│   ├── gallery.py         # HTML exhibition page builder
│   └── techniques/        # one module per technique
│       ├── truchet.py
│       ├── flowfield.py
│       ├── landscape.py
│       ├── mandala.py
│       ├── circles.py
│       ├── waves.py
│       ├── lsystem.py
│       └── mondrian.py
├── examples/              # sample outputs
├── README.md
├── LICENSE
└── .gitignore
```

### Adding a new technique

1. **Create a module** in `artgen/techniques/`:

```python
from ..base import Technique
from ..core import hsl
from ..registry import register

@register
class MyArt(Technique):
    slug = "myart"
    name = "My Art Technique"
    description = "What it does, briefly."

    @classmethod
    def default_params(cls):
        return dict(hue_base=200, count=100)

    @property
    def background(self):
        return hsl(self.p("hue_base"), 30, 10)

    def generate(self):
        # Return inner SVG markup (inside <svg>...</svg>)
        return f'<circle cx="{self.w/2}" cy="{self.h/2}" r="100"/>'
```

2. **Import it** in `artgen/registry.py`:

```python
from .techniques import myart  # add this line
```

3. **Add presets** (optional):

```python
add_preset("myart", "Cool Blue", hue_base=200, count=50)
add_preset("myart", "Warm Red", hue_base=10, count=200)
```

That's it — the technique automatically appears in `--list`, `--gallery`, and `--technique`.

## PNG export

Most operating systems don't support SVG wallpapers directly. Add `--png` to rasterize:

```bash
python artgen.py --wallpaper --gallery --png
```

The exporter **auto-detects** the best available converter:

| Converter | Install | Notes |
|-----------|---------|-------|
| `rsvg-convert` | `librsvg2-bin` (Debian/Ubuntu) / `librsvg` (Homebrew) | Fastest, recommended |
| `inkscape` | [inkscape.org](https://inkscape.org) | Reliable but heavy |
| `cairosvg` | `pip install cairosvg` | Pure-Python option |
| `chromium` | system browser | Slowest, but usually pre-installed |

## Resolution presets

| Preset | Dimensions | Use case |
|--------|-----------|----------|
| `preview` | 800×600 | Fast iteration |
| `square` | 1000×1000 | Social media |
| `1080p` | 1920×1080 | Full HD wallpaper |
| `2k` | 2560×1440 | QHD wallpaper (`--wallpaper`) |
| `4k` | 3840×2160 | 4K UHD wallpaper |

All techniques scale their parameters proportionally — a flow field looks just as dense at 4K as at preview size.

## Programmatic API

You can use the package directly in Python:

```python
from artgen import get_technique

# Render a single piece
Circles = get_technique("circles")
tech = Circles(2560, 1440, seed=42, hue_base=15)
svg = tech.render()

with open("wallpaper.svg", "w") as f:
    f.write(svg)
```

## Contributing

Ideas for new techniques: Voronoi mosaics, DLA (diffusion-limited aggregation), Perlin-noise terrain maps, Penrose tilings, spirograph curves. Please open an issue to discuss before submitting a pull request.

## License

[MIT](LICENSE) — free to use, modify, and share. Generated artwork is yours to keep.
