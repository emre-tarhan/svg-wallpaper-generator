# 🎨 svg-wallpaper-generator

<p align="center">
  <img src="examples/flowfield_2_deep_sea.png" width="700" alt="Flow Field — Deep Sea">
</p>

A dependency-free procedural art generator that produces **scalable vector wallpapers** in SVG and **raster PNG** format. Four generative techniques, curated color palettes, and resolution presets from preview all the way to 4K — all from a single Python script with **zero external dependencies**.

```bash
python artgen.py --wallpaper --gallery --png
```

---

## Gallery

All examples below were generated with `--seed 42`. Different seeds produce completely different artwork.

### 🌀 Truchet Mosaic

Geometric tiles with randomized arc orientations forming flowing curves and loops.

| | | |
|:---:|:---:|:---:|
| ![Navy & Gold](examples/truchet_1_navy_ve_gold.png) | ![Graphite Minimal](examples/truchet_2_graphite_minimal.png) | ![Turquoise Flow](examples/truchet_3_turquoise_flow.png) |
| *Navy & Gold* | *Graphite Minimal* | *Turquoise Flow* |

### 🌊 Flow Field

Thousands of particles drifting through a trigonometric noise field — organic, liquid-looking texture.

| | | |
|:---:|:---:|:---:|
| ![Sunrise](examples/flowfield_1_sunrise.png) | ![Deep Sea](examples/flowfield_2_deep_sea.png) | ![Purple Mist](examples/flowfield_3_purple_mist.png) |
| *Sunrise* | *Deep Sea* | *Purple Mist* |

### 🏔️ Procedural Landscape

Fractal midpoint-displacement mountains with gradient sunset skies.

| | | |
|:---:|:---:|:---:|
| ![Crimson Dusk](examples/landscape_1_crimson_dusk.png) | ![Polar Night](examples/landscape_2_polar_night.png) | ![Desert Mirage](examples/landscape_3_desert_mirage.png) |
| *Crimson Dusk* | *Polar Night* | *Desert Mirage* |

---

## Features

- **Zero dependencies** — runs on any Python 3.8+ with only the standard library
- **PNG export** — `--png` flag rasterizes SVGs to actual desktop wallpapers (auto-detects `rsvg-convert`, `inkscape`, `cairosvg`, or `chromium`)
- **True 2K / 4K output** — vector SVG stays sharp at any resolution; PNG rasterizes at the exact pixel dimensions you request
- **Reproducible** — fixed seeds produce identical output every time (like Minecraft seeds)
- **Curated presets** — hand-tuned color palettes for each technique
- **Gallery mode** — generates a browsable HTML index alongside the images

## Quick start

```bash
# 2K wallpapers as PNG — ready to set as desktop background
python artgen.py --wallpaper --gallery --png

# SVG only (no PNG conversion)
python artgen.py --wallpaper --gallery

# Open the gallery in your browser
xdg-open output/gallery_*/index.html   # Linux
open output/gallery_*/index.html       # macOS
```

## Usage

```
python artgen.py [options]

Options:
  --seed SEED       Random seed for reproducible output
  --gallery         Render the curated preset gallery (recommended)
  --all             Render one piece per technique (collection)
  --res RES         Output resolution: preview, square, 1080p, 2k, 4k
  --wallpaper       Shortcut for --res 2k (2560×1440)
  --png             Also export PNG alongside SVG (auto-detects converter)
  --out DIR         Output directory (default: output)
```

### Examples

```bash
# 2K wallpapers as PNG — ready to use on your desktop
python artgen.py --wallpaper --gallery --png

# Reproducible run with a known seed
python artgen.py --wallpaper --gallery --png --seed 42

# 4K PNG collection of all four techniques
python artgen.py --res 4k --all --png

# Quick SVG-only preview (no PNG conversion)
python artgen.py --gallery
```

## How seeds work

The `--seed` parameter works exactly like a Minecraft seed: the same number always produces the same artwork, pixel-for-pixel. This lets you:

- **Reproduce** a piece you liked — just remember the seed number
- **Share** a cool result — send someone the seed and they get the identical image
- **Explore** — try different seeds to discover new compositions

Each technique gets an independent sub-seed derived from the main seed, so they don't interfere with each other.

## Resolution presets

| Preset | Dimensions | Use case |
|--------|-----------|----------|
| `preview` | 800×600 | Fast iteration, README examples |
| `square` | 1000×1000 | Social media / Instagram |
| `1080p` | 1920×1080 | Full HD wallpaper |
| `2k` | 2560×1440 | QHD wallpaper (`--wallpaper` shortcut) |
| `4k` | 3840×2160 | 4K UHD wallpaper |

All techniques scale their internal parameters (stroke widths, particle counts, element sizes) proportionally — a flow field looks just as dense at 4K as it does at preview size.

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

If none is found, the script prints a helpful message and falls back to SVG-only output.

## Techniques

### 🌀 Truchet Mosaic
Each grid cell contains two quarter-arcs in one of two orientations. When tiles are placed randomly, neighboring arcs join into continuous flowing curves, loops, and tunnels.

### 🌊 Flow Field
Particles are dropped onto a canvas and traced through a vector field built from layered sine/cosine functions. Where the field converges, trails bunch into dense streams; where it diverges, they fan out into mist.

### 🏔️ Procedural Landscape
Terrain is generated using the classic **midpoint displacement** algorithm: start with a line segment, repeatedly displace each midpoint by a random amount scaled down each iteration. Multiple layers create atmospheric depth.

### 🔆 Mandala
A single radial "wedge" of shapes is designed and then rotated *N* times around the center, where *N* is the symmetry order (6, 8, 10, 12, or 16).

## Using wallpapers

```bash
# Generate PNGs ready for your desktop
python artgen.py --wallpaper --gallery --png
```

Then use the PNG files as desktop backgrounds:

- **macOS:** System Settings → Desktop → drag the PNG in
- **Windows:** Settings → Personalization → Background → Browse
- **Linux (GNOME):** `gsettings set org.gnome.desktop.background picture-uri "file:///path/to/wallpaper.png"`

## Contributing

Ideas for new techniques or presets: Voronoi cell mosaics, L-system fractals, wave interference patterns, new color palettes. Please open an issue to discuss before submitting a pull request.

## License

[MIT](LICENSE) — free to use, modify, and share. Generated artwork is yours to keep.
